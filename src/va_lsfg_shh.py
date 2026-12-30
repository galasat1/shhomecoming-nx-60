# va_lsfg_shh.py <src>: ghep lsfg_switch (deko3d) vao shh-nx. Chay lai nhieu lan van an toan.
import sys, os
R=sys.argv[1]
def edit(path, old, new, once=True):
    p=os.path.join(R,path); t=open(p,encoding='utf-8').read()
    if new in t: print('  da co:', path); return
    assert t.count(old)==1, f'{path}: tim thay {t.count(old)} lan: {old[:60]!r}'
    open(p,'w',encoding='utf-8').write(t.replace(old,new)); print('  sua:', path)
P='app/thirdparty/plume/'
edit(P+'plume_deko3d.h','        bool leanBarriers = false;\n',
 '        bool leanBarriers = false;\n        // shh-nx LSFG (Me 20/12/2026): swapchain khong nen (blit khung sinh vao anh nen treo GPU) + du compute jobs\n        bool swapchainUncompressed = false;\n        uint32_t computeJobs = 0;\n')
edit(P+'plume_deko3d.cpp','        qm.perWarpScratchMemorySize = 64u << 10;\n',
 '        qm.perWarpScratchMemorySize = 64u << 10;\n        if (g_deko3dOptions.computeJobs) {\n            qm.maxConcurrentComputeJobs = g_deko3dOptions.computeJobs;  // shh-nx LSFG\n            logf("queue: %u compute jobs (LSFG)", g_deko3dOptions.computeJobs);\n        }\n')
edit(P+'plume_deko3d_commands.cpp',
 '            m.flags = DkImageFlags_UsageRender | DkImageFlags_UsagePresent | DkImageFlags_HwCompression | DkImageFlags_Usage2DEngine;\n',
 '            m.flags = DkImageFlags_UsageRender | DkImageFlags_UsagePresent | DkImageFlags_Usage2DEngine |\n                      (g_deko3dOptions.swapchainUncompressed ? 0u : uint32_t(DkImageFlags_HwCompression));  // shh-nx LSFG\n')
G='app/src/renut_engine/gpu/'
edit(G+'banjo_renut_deko3d.cpp','  plume::Deko3DSetOptions(options);\n',
 '#if defined(SHH_LSFG)\n  // shh-nx LSFG (Me 20/12/2026): doc ini som, truoc khi tao device/swapchain\n  lsw_set_port_folder("sdmc:/switch/shh-nx");\n  if (lsw_load_config("sdmc:/switch/shh-nx/lsfg.ini") != 0) lsw_load_config(nullptr);\n  if (lsw_config()->enabled) {\n    options.swapchainUncompressed = true;\n    options.computeJobs = 512;\n    REXLOG_INFO("[lsfg-shh] bat: x{} flow 1/{} {} cao cam tay {}", lsw_config()->multiplier, lsw_config()->flow,\n                lsw_config()->performance ? "Performance" : "Quality", lsw_config()->height_handheld);\n  }\n#endif\n  plume::Deko3DSetOptions(options);\n')
edit(G+'banjo_renut_deko3d.cpp','#include "renut_engine/gpu/banjo_renut_deko3d.h"\n',
 '#include "renut_engine/gpu/banjo_renut_deko3d.h"\n#if defined(SHH_LSFG)\n#include <lsfg_switch.h>\n#endif\n')
edit(G+'backend/video.cpp','  const uint32_t images = double_buffer ? 2u : kFramesInFlight + 1;\n',
 '  uint32_t images = double_buffer ? 2u : kFramesInFlight + 1;\n#if defined(SHH_LSFG)\n  if (lsw_config()->enabled && !double_buffer)\n    images += 1;  // shh-nx LSFG: 2 anh moi khung (sinh + that)\n#endif\n')
edit(G+'backend/video.cpp','#include "renut_engine/gpu/backend/video_internal.h"\n',
 '#include "renut_engine/gpu/backend/video_internal.h"\n#if defined(SHH_LSFG)\n#include <lsfg_switch.h>\n#endif\n')
edit(G+'backend/present.cpp','#include <plume_deko3d.h>  // banjo-nx: banjo_renut_capture_raw\'s format check\n',
 '#include <plume_deko3d.h>  // banjo-nx: banjo_renut_capture_raw\'s format check\n#if defined(SHH_LSFG)\n#include <lsfg_switch.h>\n#endif\n')
HOOK='''// Records the back-buffer pass and presents. Caller holds s.mutex.
void PresentLocked(VideoState &s, const PresentImage *image) {'''
FN='''#if defined(SHH_LSFG) && defined(PLUME_DEKO3D)
// shh-nx LSFG (Me 20/12/2026, lsfg_switch nhanh deko3d): moi khung that -> blit vao generator, chay chain, blit khung sinh
// vao 1 anh swapchain nua; PresentLocked hien khung sinh truoc, khung that sau (FIFO swap interval 1 -> moi anh 1 vblank).
namespace lsfg_shh {
LswDk *g = nullptr;
uint32_t g_w = 0, g_h = 0;
bool g_failed = false;
uint64_t n_real = 0, n_gen = 0, n_skip = 0, n_err = 0;
std::chrono::steady_clock::time_point t_log{};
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
// Tra chi so anh swapchain da ghi khung sinh, -1 neu khong.
int Frame(VideoState &s, plume::RenderCommandList *cmd, plume::RenderTexture *back, uint32_t back_index, uint32_t w,
          uint32_t h) {
  if (g_failed || !lsw_config()->enabled)
    return -1;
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
    if (!g) {
      g_failed = true;
      REXLOG_ERROR("[lsfg-shh] tat (khong tao duoc generator): {}", err);
      return -1;
    }
    g_w = w;
    g_h = h;
    REXLOG_INFO("[lsfg-shh] generator {}x{} cho man {}x{}", lsw_dk_width(g), lsw_dk_height(g), w, h);
  }
  const double now = std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
  const LswPlan p = lsw_schedule(now, true, true);
  ++n_real;
  if (p.reset_history)
    lsw_dk_reset(g);
  if (p.passthrough || !p.update_history) {
    ++n_skip;
    Log();
    return -1;
  }
  DkCmdBuf dk = static_cast<plume::Deko3DCommandList *>(cmd)->cmd;
  const DkImage *back_img = &static_cast<plume::Deko3DTexture *>(back)->image;
  constexpr uint32_t kInv = DkInvalidateFlags_Image | DkInvalidateFlags_L2Cache;
  dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
  Blit(dk, back_img, w, h, lsw_dk_input(g), lsw_dk_width(g), lsw_dk_height(g));
  dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
  lsw_dk_record(g, dk);
  dkCmdBufBarrier(dk, DkBarrier_Full, kInv | DkInvalidateFlags_Shader | DkInvalidateFlags_Descriptors);
  int gen = -1;
  if (lsw_dk_ready(g) && p.count > 0) {
    uint32_t idx = 0;
    if (s.swap_chain->acquireTexture(nullptr, &idx) && idx != back_index) {
      auto *t = static_cast<plume::Deko3DTexture *>(s.swap_chain->getTexture(idx));
      Blit(dk, lsw_dk_generated(g, 0), lsw_dk_width(g), lsw_dk_height(g), &t->image, w, h);
      dkCmdBufBarrier(dk, DkBarrier_Full, kInv);
      gen = int(idx);
      ++n_gen;
    } else {
      ++n_err;
    }
  }
  Log();
  return gen;
}
}  // namespace lsfg_shh
#endif

'''
edit(G+'backend/present.cpp', HOOK, FN+HOOK)
edit(G+'backend/present.cpp','''                plume::RenderTextureBarrier(back, plume::RenderTextureLayout::PRESENT));

  plume::RenderCommandSemaphore *present_semaphore''','''                plume::RenderTextureBarrier(back, plume::RenderTextureLayout::PRESENT));
  int lsfg_gen = -1;
#if defined(SHH_LSFG) && defined(PLUME_DEKO3D)
  lsfg_gen = lsfg_shh::Frame(s, cmd, back, image_index, out_w, out_h);
#endif

  plume::RenderCommandSemaphore *present_semaphore''')
edit(G+'backend/present.cpp','''    render_thread::WaitScope wait;
    presented = s.swap_chain->present(image_index, waits, 1);''','''    render_thread::WaitScope wait;
    if (lsfg_gen >= 0)
      s.swap_chain->present(uint32_t(lsfg_gen), nullptr, 0);  // shh-nx LSFG: khung sinh truoc
    presented = s.swap_chain->present(image_index, waits, 1);''')
p=os.path.join(R,'app/CMakeLists.txt'); t=open(p,encoding='utf-8').read()
if 'SHH_LSFG' not in t:
    t+='''
# shh-nx LSFG (Me 20/12/2026): lsfg_switch (deko3d), cau hinh sdmc:/switch/shh-nx/lsfg.ini hoac sdmc:/config/lsfg/lsfg.ini
option(SHH_LSFG "LSFG frame generation (lsfg_switch)" OFF)
if(SHH_LSFG)
  set(LSFG_SWITCH_VULKAN OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_GL OFF CACHE BOOL "" FORCE)
  add_subdirectory(/mnt/c/port/tools/lsfg/lsfg_switch ${CMAKE_BINARY_DIR}/lsfg_switch)
  target_link_libraries(lsfg_switch PRIVATE rex::runtime)
  target_link_libraries(shh_renut_gpu PRIVATE lsfg_switch)
  target_compile_definitions(shh_renut_gpu PRIVATE SHH_LSFG=1)
  target_link_libraries(shh PRIVATE lsfg_switch)
endif()
'''
    open(p,'w',encoding='utf-8').write(t); print('  sua: app/CMakeLists.txt')
print('XONG')
