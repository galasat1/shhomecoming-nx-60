# va_present_v2.py <src>: viet lai phan LSFG trong present.cpp (v2: moi luc chi giu 1 anh swapchain).
# Lam lai tu present.cpp goc (~/hoc/SHH-NX-PORT) + phan FPS cho Status Monitor.
import sys, os, shutil
R = sys.argv[1]; P = os.path.join(R, 'app/src/renut_engine/gpu/backend/present.cpp')
shutil.copy(os.path.expanduser('~/hoc/SHH-NX-PORT/app/src/renut_engine/gpu/backend/present.cpp'), P)
t = open(P, encoding='utf-8').read()
def rep(old, new):
    global t
    assert t.count(old) == 1, old[:70]
    t = t.replace(old, new)
rep('#include <plume_deko3d.h>  // banjo-nx: banjo_renut_capture_raw\'s format check\n',
    '#include <plume_deko3d.h>  // banjo-nx: banjo_renut_capture_raw\'s format check\n#if defined(SHH_LSFG)\n#include <lsfg_switch.h>\n#endif\n')
FN = r'''#if defined(SHH_LSFG) && defined(PLUME_DEKO3D)
// shh-nx LSFG v2 (Me 20/12/2026): moi luc chi giu 1 anh swapchain (giu 2 -> dkQueueAcquireImage fatal 2359-0001).
// Khung co khung sinh: chep khung that sang anh rieng, blit khung sinh vao anh dang ve -> present (khung sinh);
// roi xin anh moi, blit khung that vao bang cmdbuf rieng -> present (khung that). FIFO interval 1: moi anh 1 vblank.
namespace lsfg_shh {
LswDk *g = nullptr;
uint32_t g_w = 0, g_h = 0;
bool g_failed = false;
uint64_t n_real = 0, n_gen = 0, n_skip = 0, n_err = 0;
std::atomic<uint64_t> g_gen_total{0};  // tong khung LSFG da hien (Status Monitor)
std::chrono::steady_clock::time_point t_log{};
DkMemBlock real_mem = nullptr;
DkImageLayout real_layout{};
DkImage real_img{};
uint32_t real_w = 0, real_h = 0;
struct Cmd {
  DkMemBlock mem = nullptr;
  DkCmdBuf cb = nullptr;
  DkFence fence{};
  bool used = false;
};
Cmd cmds[2];
uint32_t cmd_turn = 0;
constexpr uint32_t kCmdMem = 64u << 10;
constexpr uint32_t kInv = DkInvalidateFlags_Image | DkInvalidateFlags_L2Cache;

void Blit(DkCmdBuf cmd, const DkImage *src, uint32_t sw, uint32_t sh, const DkImage *dst, uint32_t dw, uint32_t dh) {
  DkImageView sv, dv;
  dkImageViewDefaults(&sv, src);
  dkImageViewDefaults(&dv, dst);
  DkImageRect sr{0, 0, 0, sw, sh, 1}, dr{0, 0, 0, dw, dh, 1};
  dkCmdBufBlitImage(cmd, &sv, &sr, &dv, &dr, DkBlitFlag_FilterLinear, 0);
}
void Log() {
  const auto now = std::chrono::steady_clock::now();
  if (t_log.time_since_epoch().count() == 0) { t_log = now; return; }
  if (now - t_log < std::chrono::seconds(10)) return;
  const double sec = std::chrono::duration<double>(now - t_log).count();
  REXLOG_INFO("[lsfg-dem] {:.1f} s: khung that {} ({:.1f} fps), LSFG hien {}, bo qua {}, loi {} -> hien thi {:.1f} fps", sec,
              n_real, n_real / sec, n_gen, n_skip, n_err, (n_real + n_gen) / sec);
  n_real = n_gen = n_skip = n_err = 0;
  t_log = now;
}
bool EnsureReal(DkDevice dev, DkImageFormat fmt, uint32_t w, uint32_t h) {
  if (real_mem && real_w == w && real_h == h) return true;
  if (real_mem) { dkMemBlockDestroy(real_mem); real_mem = nullptr; }
  DkImageLayoutMaker m;
  dkImageLayoutMakerDefaults(&m, dev);
  m.flags = DkImageFlags_Usage2DEngine;
  m.format = fmt;
  m.dimensions[0] = w;
  m.dimensions[1] = h;
  dkImageLayoutInitialize(&real_layout, &m);
  const uint32_t align = std::max<uint32_t>(dkImageLayoutGetAlignment(&real_layout), DK_MEMBLOCK_ALIGNMENT);
  const uint32_t size = (uint32_t(dkImageLayoutGetSize(&real_layout)) + align - 1) & ~(align - 1);
  DkMemBlockMaker bm;
  dkMemBlockMakerDefaults(&bm, dev, size);
  bm.flags = DkMemBlockFlags_GpuCached | DkMemBlockFlags_Image;
  real_mem = dkMemBlockCreate(&bm);
  if (!real_mem) return false;
  dkImageInitialize(&real_img, &real_layout, real_mem, 0);
  real_w = w;
  real_h = h;
  return true;
}
bool EnsureCmds(DkDevice dev) {
  if (cmds[0].cb) return true;
  for (Cmd &c : cmds) {
    DkMemBlockMaker bm;
    dkMemBlockMakerDefaults(&bm, dev, kCmdMem);
    bm.flags = DkMemBlockFlags_CpuUncached | DkMemBlockFlags_GpuCached;
    c.mem = dkMemBlockCreate(&bm);
    DkCmdBufMaker cm;
    dkCmdBufMakerDefaults(&cm, dev);
    c.cb = dkCmdBufCreate(&cm);
    if (!c.mem || !c.cb) return false;
  }
  return true;
}
// Ghi vao cmd cua plume (sau khi khung that da ve vao back). true = back gio chua KHUNG SINH; PresentReal phai goi sau.
bool Frame(VideoState &s, plume::RenderCommandList *cmd, plume::RenderTexture *back, uint32_t w, uint32_t h) {
  if (g_failed || !lsw_config()->enabled) return false;
  auto *dev = static_cast<plume::Deko3DDevice *>(s.device.get());
  if (g && (g_w != w || g_h != h)) {
    dkQueueWaitIdle(dev->queue);
    lsw_dk_destroy(g);
    g = nullptr;
  }
  if (!g) {
    char err[256] = {};
    lsw_set_docked(h > 720);
    g = lsw_dk_create(dev->dk, w, h, err, sizeof err);
    if (!g || !EnsureCmds(dev->dk)) {
      g_failed = true;
      REXLOG_ERROR("[lsfg-shh] tat (khong tao duoc generator): {}", err);
      return false;
    }
    g_w = w;
    g_h = h;
    REXLOG_INFO("[lsfg-shh] v2 generator {}x{} cho man {}x{}", lsw_dk_width(g), lsw_dk_height(g), w, h);
  }
  const double now = std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
  const LswPlan p = lsw_schedule(now, true, true);
  ++n_real;
  if (p.reset_history) lsw_dk_reset(g);
  if (p.passthrough || !p.update_history) { ++n_skip; Log(); return false; }
  auto *bt = static_cast<plume::Deko3DTexture *>(back);
  DkCmdBuf dk = static_cast<plume::Deko3DCommandList *>(cmd)->cmd;
  dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
  Blit(dk, &bt->image, w, h, lsw_dk_input(g), lsw_dk_width(g), lsw_dk_height(g));
  dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
  lsw_dk_record(g, dk);
  dkCmdBufBarrier(dk, DkBarrier_Full, kInv | DkInvalidateFlags_Shader | DkInvalidateFlags_Descriptors);
  bool gen = false;
  if (lsw_dk_ready(g) && p.count > 0) {
    if (EnsureReal(dev->dk, bt->format, w, h)) {
      Blit(dk, &bt->image, w, h, &real_img, w, h);        // giu khung that
      dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
      Blit(dk, lsw_dk_generated(g, 0), lsw_dk_width(g), lsw_dk_height(g), &bt->image, w, h);  // khung sinh vao back
      dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
      gen = true;
    } else {
      ++n_err;
    }
  }
  Log();
  return gen;
}
// Sau khi da present khung sinh: xin anh moi, chep khung that vao, present.
void PresentReal(VideoState &s) {
  auto *dev = static_cast<plume::Deko3DDevice *>(s.device.get());
  uint32_t idx = 0;
  if (!s.swap_chain->acquireTexture(nullptr, &idx)) { ++n_err; return; }
  Cmd &c = cmds[cmd_turn];
  cmd_turn ^= 1u;
  if (c.used) dkFenceWait(&c.fence, -1);
  dkCmdBufClear(c.cb);
  dkCmdBufAddMemory(c.cb, c.mem, 0, kCmdMem);
  auto *t = static_cast<plume::Deko3DTexture *>(s.swap_chain->getTexture(idx));
  dkCmdBufBarrier(c.cb, DkBarrier_Full, kInv);
  Blit(c.cb, &real_img, real_w, real_h, &t->image, real_w, real_h);
  dkCmdBufBarrier(c.cb, DkBarrier_Full, kInv);
  dkCmdBufSignalFence(c.cb, &c.fence, false);
  DkCmdList list = dkCmdBufFinishList(c.cb);
  dkQueueSubmitCommands(dev->queue, list);
  c.used = true;
  s.swap_chain->present(idx, nullptr, 0);
  ++n_gen;
  g_gen_total.fetch_add(1, std::memory_order_relaxed);
}
}  // namespace lsfg_shh
// switch_saltynx.cpp (weak) doc so nay de overlay hien "that/hien thi"
extern "C" uint64_t lsw_extra_presented(void) { return lsfg_shh::g_gen_total.load(std::memory_order_relaxed); }
#endif

'''
HOOK = '// Records the back-buffer pass and presents. Caller holds s.mutex.\nvoid PresentLocked(VideoState &s, const PresentImage *image) {'
rep(HOOK, FN + HOOK)
rep('''  cmd->setFramebuffer(nullptr);
  cmd->barriers(plume::RenderBarrierStage::GRAPHICS,
                plume::RenderTextureBarrier(back, plume::RenderTextureLayout::PRESENT));
''', '''  cmd->setFramebuffer(nullptr);
  cmd->barriers(plume::RenderBarrierStage::GRAPHICS,
                plume::RenderTextureBarrier(back, plume::RenderTextureLayout::PRESENT));
  bool lsfg_gen = false;
#if defined(SHH_LSFG) && defined(PLUME_DEKO3D)
  lsfg_gen = lsfg_shh::Frame(s, cmd, back, out_w, out_h);
#endif
''')
rep('''    presented = s.swap_chain->present(image_index, waits, 1);
  }''', '''    presented = s.swap_chain->present(image_index, waits, 1);
#if defined(SHH_LSFG) && defined(PLUME_DEKO3D)
    if (presented && lsfg_gen)
      lsfg_shh::PresentReal(s);  // khung sinh vua hien; gio khung that
#endif
  }''')
open(P, 'w', encoding='utf-8').write(t); print('XONG present v2')