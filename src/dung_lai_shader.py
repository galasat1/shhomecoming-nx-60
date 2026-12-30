# dung_lai_shader.py <nro> <out_dir>: dung lai app/out/renut_switch (deko3d_glsl.bin + .cpp, spirv_cache.zst, shader_cache_switch.cpp) tu NRO da build
import struct, sys, os, re, hashlib
nro=open(sys.argv[1],'rb').read(); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
def zstd_len(b,j):
    fhd=b[j+4]; fcs=fhd>>6; single=(fhd>>5)&1; chk=(fhd>>2)&1; did=fhd&3
    p=j+5+(0 if single else 1)+[0,1,2,4][did]+[1 if single else 0,2,4,8][fcs]
    while True:
        h=int.from_bytes(b[p:p+3],'little'); last=h&1; typ=(h>>1)&3; sz=h>>3; p+=3
        p+= 1 if typ==1 else sz
        if last: break
    return p+(4 if chk else 0)-j
# 1 GLSL package
i=nro.find(b'BDKG'); n,toff,doff=struct.unpack_from('<I',nro,i+8)[0],struct.unpack_from('<I',nro,i+16)[0],struct.unpack_from('<I',nro,i+20)[0]
end=max(doff+o+c for k in range(n) for (_,o,c) in [struct.unpack_from('<QII',nro,i+toff+k*56)])
pkg=nro[i:i+end]; open(f'{out}/deko3d_glsl.bin','wb').write(pkg)
open(f'{out}/deko3d_glsl_switch.cpp','w').write(
 '// tach lai tu shh.nro 1.1 (dung_lai_shader.py)\n#include <cstddef>\n#include <cstdint>\n'
 '__asm__(".section .rodata.banjo_deko3d_glsl,\\"a\\"\\n"\n        ".global g_deko3dGlslPackage\\n"\n        ".type g_deko3dGlslPackage, %object\\n"\n'
 '        ".balign 16\\n"\n        "g_deko3dGlslPackage:\\n"\n        ".incbin \\"'+os.path.abspath(f'{out}/deko3d_glsl.bin')+'\\"\\n"\n'
 '        ".size g_deko3dGlslPackage, .-g_deko3dGlslPackage\\n"\n        ".previous\\n");\n'
 f'extern const size_t g_deko3dGlslPackageSize = {len(pkg)};\n')
# 2 entries
shd='app/shaders'; hs={int(m.group(1),16) for f in os.listdir(shd) for m in [re.match(r'[pv]s_([0-9a-f]{16})\.bin',f)] if m}
base=None
for j in range(0x33e1000-0x10000+0x10000, len(nro)-120, 8):
    if struct.unpack_from('<Q',nro,j)[0] in hs and all(struct.unpack_from('<Q',nro,j+120*k)[0] in hs for k in range(5)):
        base=j; break
E=[struct.unpack_from('<QIIIIIII8I8IIIIII',nro,base+k*120) for k in range(893)]
assert all(e[0] in hs for e in E)
vi=max(e[-5]+e[-4] for e in E); li=max(e[-3]+e[-2] for e in E); sp=max(e[3]+e[4] for e in E)
vbase=base-(vi+1)*8; V=[struct.unpack_from('<BBBBBBH',nro,vbase+8*k) for k in range(vi+1)]
assert V[-1]==(0,)*7 and all(v[2]<96 for v in V), 'vertex inputs khong khop'
lbase=vbase-(li+1)*20; Lt=[struct.unpack_from('<5I',nro,lbase+20*k) for k in range(li+1)]
if not (Lt[-1]==(0,)*5 and all(l[0]<512 for l in Lt)):
    lbase=vbase-((li+1)*20+7)//8*8; Lt=[struct.unpack_from('<5I',nro,lbase+20*k) for k in range(li+1)]
assert Lt[-1]==(0,)*5 and all(l[0]<512 for l in Lt), 'literals khong khop'
# 3 spirv zst
z=None
for m in re.finditer(re.escape(b'\x28\xb5\x2f\xfd'),nro):
    j=m.start()
    if nro[j+4]>>6==2 and struct.unpack_from('<I',nro,j+5)[0]==sp: z=j; break
    if nro[j+4]>>6==3 and struct.unpack_from('<Q',nro,j+5)[0]==sp: z=j; break
zl=zstd_len(nro,z); blob=nro[z:z+zl]; open(f'{out}/spirv_cache.zst','wb').write(blob)
L=['#include "renut_engine/gpu/shaders/shader_cache.h"','ShaderCacheEntry g_shaderCacheEntries[] = {']
for e in E:
    L.append('\t{ 0x%X, %d, %d, %d, %d, %d, 0x%X, 0x%X, { %s }, { %s }, %d, %d, %d, %d, 0x%X },'%(e[0],e[1],e[2],e[3],e[4],e[5],e[6],e[7],
      ', '.join('0x%X'%x for x in e[8:16]), ', '.join('0x%X'%x for x in e[16:24]), e[24],e[25],e[26],e[27],e[28]))
L.append('};'); L.append('ShaderVertexInput g_shaderVertexInputs[] = {')
L+=['\t{ %d, %d, %d, %d, %d, %d, %d },'%v for v in V]; L.append('};'); L.append('ShaderLiteral g_shaderLiterals[] = {')
L+=['\t{ %d, { 0x%X, 0x%X, 0x%X, 0x%X } },'%l for l in Lt]; L.append('};')
L+=['const uint8_t g_compressedDxilCache[] = {0};','const size_t g_dxilCacheCompressedSize = 0;','const size_t g_dxilCacheDecompressedSize = 0;',
 '__asm__(".section .rodata.banjo_renut_spirv,\\"a\\"\\n"\n        ".global g_compressedSpirvCache\\n"\n        ".type g_compressedSpirvCache, %object\\n"\n        ".balign 16\\n"\n        "g_compressedSpirvCache:\\n"\n        ".incbin \\"'+os.path.abspath(f'{out}/spirv_cache.zst')+'\\"\\n"\n        ".size g_compressedSpirvCache, .-g_compressedSpirvCache\\n"\n        ".previous\\n");',
 f'const size_t g_spirvCacheCompressedSize = {zl};', f'const size_t g_spirvCacheDecompressedSize = {sp};',
 'const size_t g_shaderCacheEntryCount = 893;','extern const uint32_t g_shaderCacheLayout = 7;']
open(f'{out}/shader_cache_switch.cpp','w').write('\n'.join(L)+'\n')
print(f'OK glsl {len(pkg)} | entries@{hex(base)} vi {vi+1}@{hex(vbase)} lit {li+1}@{hex(lbase)} | spirv zst {zl} -> {sp}')
