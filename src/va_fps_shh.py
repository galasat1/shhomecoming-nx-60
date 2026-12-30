# va_fps_shh.py <src>: Status Monitor hien "that/hien thi" cho shh-nx co LSFG (giong Downpour, LSFG-1S)
import sys, os
R=sys.argv[1]
def edit(path, old, new):
    p=os.path.join(R,path); t=open(p,encoding='utf-8').read()
    if new in t: print('  da co:', path); return
    assert t.count(old)==1, f'{path}: thay {t.count(old)} lan: {old[:70]!r}'
    open(p,'w',encoding='utf-8').write(t.replace(old,new)); print('  sua:', path)
G='app/src/renut_engine/gpu/backend/present.cpp'
edit(G,'uint64_t n_real = 0, n_gen = 0, n_skip = 0, n_err = 0;\n',
 'uint64_t n_real = 0, n_gen = 0, n_skip = 0, n_err = 0;\nstd::atomic<uint64_t> g_gen_total{0};  // tong khung LSFG da hien (Status Monitor)\n')
edit(G,'      gen = int(idx);\n      ++n_gen;\n','      gen = int(idx);\n      ++n_gen;\n      g_gen_total.fetch_add(1, std::memory_order_relaxed);\n')
edit(G,'}  // namespace lsfg_shh\n#endif\n',
 '}  // namespace lsfg_shh\n// switch_saltynx.cpp (weak) doc so nay de overlay hien "that/hien thi"\nextern "C" uint64_t lsw_extra_presented(void) { return lsfg_shh::g_gen_total.load(std::memory_order_relaxed); }\n#endif\n')
S='sdk/src/ui/switch_saltynx.cpp'
edit(S,'#include "rex/ui/switch_saltynx.h"\n',
 '#include "rex/ui/switch_saltynx.h"\n\n// LSFG (shh-nx, Me 20/12/2026): weak de build khong LSFG van chay.\nextern "C" __attribute__((weak)) unsigned long long lsw_extra_presented(void);\n')
old='''  const uint64_t now = armGetSystemTick();
  if (g_tick_previous != 0) {
    const uint64_t jump = now - g_tick_previous;
    block->ticks[g_tick_pos] = uint32_t(jump > 0xFFFFFFFFull ? 0xFFFFFFFFull : jump);
    g_tick_pos = (g_tick_pos + 1) % 10;
    ++g_frames;
    block->frame_number = g_frames;
  }
  g_tick_previous = now;
'''
new='''  const uint64_t now = armGetSystemTick();
  // LSFG-1S: khi co LSFG, ticks[] = khoang trung binh cua so khung DA HIEN (that + LSFG) trong cua so ~1 giay ->
  // Status Monitor (ban sua) hien "that/hien thi"; truong fps moi giay van la khung that.
  static uint64_t win_start = 0, win_real = 0, win_extra0 = 0;
  const uint64_t extra_now = lsw_extra_presented ? lsw_extra_presented() : 0;
  const uint64_t freq = armGetSystemTickFreq();
  if (win_start == 0) { win_start = now; win_extra0 = extra_now; win_real = 0; }
  else { ++win_real; }
  if (extra_now != 0) {
    if (now - win_start >= freq) {
      const double sec = double(now - win_start) / double(freq);
      const double shown = double(win_real + (extra_now - win_extra0)) / sec;
      const uint32_t per = shown > 0.5 ? uint32_t(double(freq) / shown) : 0xFFFFFFFFu;
      for (unsigned i = 0; i < 10; ++i) block->ticks[i] = per;
      win_start = now; win_extra0 = extra_now; win_real = 0;
    }
    if (g_tick_previous != 0) { ++g_frames; block->frame_number = g_frames; }
  } else if (g_tick_previous != 0) {
    const uint64_t jump = now - g_tick_previous;
    block->ticks[g_tick_pos] = uint32_t(jump > 0xFFFFFFFFull ? 0xFFFFFFFFull : jump);
    g_tick_pos = (g_tick_pos + 1) % 10;
    ++g_frames;
    block->frame_number = g_frames;
  }
  g_tick_previous = now;
'''
edit(S,old,new)
print('XONG')