#!/usr/bin/env python3
"""va_cua_so_2mb.py <guest_memory_switch.cpp> [--xem|--tra]
Can cua so RAM khach cua port ReXGlue/renut (Xbox 360) dung bien 2 MB.
Loi: virtmemFindAslr(size, kBlockSize) - tham so 2 cua libnx la VUNG DEM (guard), khong phai can le.
Cua so lech bien 2 MB -> kernel chi anh xa duoc trang 4 KB -> TLB cua A57 phu 4 MB RAM game -> doc bo nho cham.
Cach sua (nfscarbon-nx, nfsmw-nx): xin them 2 MB roi lam tron dia chi len. Ton 2 MB DIA CHI, khong ton RAM.
Giu ban goc .goc_2mb; chay nhieu lan duoc. Thu: thu_cua_so_2mb.sh. CHUA chay tren Switch."""
import sys, os, shutil
CU = "    s.base = static_cast<uint8_t*>(virtmemFindAslr(size, kBlockSize));\n"
MOI = """    /* va_cua_so_2mb: tham so 2 la vung dem, khong phai can le -> xin du 2 MB roi lam tron len. */
    {
        const uintptr_t tim = reinterpret_cast<uintptr_t>(virtmemFindAslr(size + kBlockSize, kBlockSize));
        s.base = tim ? reinterpret_cast<uint8_t*>((tim + kBlockSize - 1) & ~static_cast<uintptr_t>(kBlockSize - 1)) : nullptr;
    }
"""
f = sys.argv[1]; goc = f + '.goc_2mb'
if '--tra' in sys.argv:
    shutil.copyfile(goc, f); os.utime(f); print('da tra', f); sys.exit()
t = open(f, newline='').read()
if 'va_cua_so_2mb' in t: print('da va san', f); sys.exit()
crlf = '\r\n' in t; u = t.replace('\r\n', '\n')
if u.count(CU) != 1: sys.exit(f'KHAC: thay {u.count(CU)} cho can va trong {f}, khong dung vao')
if '--xem' in sys.argv: print('va duoc', f); sys.exit()
if not os.path.exists(goc): shutil.copyfile(f, goc)
u = u.replace(CU, MOI); open(f, 'w', newline='').write(u.replace('\n', '\r\n') if crlf else u); print('DA VA', f)
