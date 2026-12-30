#!/bin/bash
# build_shh_wsl.sh: build shh.nro (Renut deko3d) co LSFG tren WSL. Log ~/shh_lsfg/build_sw.log
cd ~/shh_lsfg/src
B=out/switch-deko-lsfg
export DEVKITPRO=/opt/devkitpro
if [ ! -f $B/CMakeCache.txt ]; then
  cmake -S app -B $B -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_TOOLCHAIN_FILE=$PWD/tools/switch/cmake/switch-devkitA64.cmake -DDEVKITPRO=/opt/devkitpro \
    -DPYTHON_EXECUTABLE=/usr/bin/python3 -DPython3_EXECUTABLE=/usr/bin/python3 \
    -DREXSDK_DIR=$PWD/sdk -DREXGLUE_SWITCH_NVK_SDK=$HOME/shd_lsfg/nvk-sdk-shd -DRENUT_DXC_OVERRIDE=$HOME/shh_lsfg/tools/dxc_wrap -DBANJO_DEKO3D_SPIRV_CROSS=$HOME/shh_lsfg/tools/sc/spirv-cross -DBANJO_DEKO3D_UAM=$HOME/shh_lsfg/tools/uam/uam || { echo CONFIG_LOI; exit 1; }
fi
cmake $B -DREXGLUE_SWITCH_NO_NVK=ON -DSHH_RENUT_RENDERER=ON -DSHH_PGO= -DSHH_LSFG=${SHH_LSFG:-ON} > /dev/null || { echo CONFIG2_LOI; exit 1; }
cmake --build $B --target shh -j6 && { ls -la $(find $B -name shh.nro); echo BUILD_XONG; } || echo BUILD_LOI