# Homecoming (shh-nx 1.1) + LSFG — quy trinh (Me 20/12/2026)

## Dung lai cay build (WSL ~/shh_lsfg/src = ban sao ~/hoc/SHH-NX-PORT 5f1b153)
1. Host rexglue: ~/shh_lsfg/build_host.sh (clang-20, ~5 phut) -> sdk/out/linux-amd64/rexglue
2. Codegen: assets/game_root/default.xex (lay tu the /switch/shh-nx/game_root, md5 a90f5eab...) -> REXGLUE=<tuyet doi> PYTHON=python3 tools/codegen.sh app (~2 phut)
3. Shader (KHONG can XenosRecomp/DXC Windows): python3 C:\port\work_shh_toi_uu\dung_lai_shader.py <shh.nro goc> app/out/renut_switch
   tach tu NRO: goi GLSL BDKG (3999 KB), bang ShaderCacheEntry 893x120 B + VertexInputs 1500 + Literals 1628 (ngay truoc bang, trong .data), SPIR-V zstd 2,25 MB -> 13,3 MB.
4. Cong cu host cho shader rieng cua Renut: ~/shh_lsfg/tools/{dxc (GitHub linux 1.10, wrapper dxc_wrap), sc/spirv-cross (~/hoc/SPIRV-Cross), uam/uam (app/thirdparty/uam + generated/ chep tu renut_nx_ultimate_base)}
5. Va LSFG: python3 va_lsfg_shh.py ~/shh_lsfg/src (plume: swapchain khong nen + 512 compute jobs; present.cpp: lsfg_shh::Frame; video.cpp: +1 anh swapchain; CMake SHH_LSFG)
6. Build: bash build_shh_wsl.sh (SHH_LSFG=OFF de build ban khong LSFG) -> out/switch-deko-lsfg/shh.nro (~1 gio lan dau, ~2 phut khi sua nho). Cho: cho.sh <giay>

## The
- python day_shh.py day <nro> | tra | ini   (goc: /switch/shh-nx/shh.nro.bak-20261220a)
- LSFG rieng: /switch/shh-nx/lsfg.ini (uu tien), khong co thi /config/lsfg/lsfg.ini. Tat: enabled = 0.
- Log: /switch/shh-nx/logs/shh_NNN.log, dong "[lsfg-shh]" (khoi tao) va "[lsfg-dem]" moi 10 s; "[renut] 10.0 s: ... fps, GPU x ms".