import re, os, subprocess, glob, shutil
H = os.path.expanduser('~')
fs = subprocess.run("grep -rl 'InputSystem::RefreshDevices' --include=*.cpp %s/shd_lsfg %s/shh_lsfg %s/sh3_lsfg %s/cf_lsfg 2>/dev/null" % (H, H, H, H), shell=True, capture_output=True, text=True).stdout.split()
for f in fs:
    t = open(f).read(); print('==', f.replace(H, '~'))
    if 'KhoaTayCam' in t: print('  da va'); continue
    # moi ham public cua InputSystem: khoa de quy dung chung (RefreshDevices goi long trong GetState)
    ten = []
    def va(m):
        n = m.group(1)
        if n in ('InputSystem', '~InputSystem', 'AttachWindow', 'SetActiveCallback', 'Setup'): return m.group(0)
        ten.append(n); return m.group(0) + '\n  std::lock_guard<std::recursive_mutex> khoa(KhoaTayCam());'
    u = re.sub(r'(?m)^[A-Za-z_][\w:<>\*& ]*?[ \*&]InputSystem::(~?\w+)\([^;{]*?\)(?: const)?(?: noexcept)? \{(?=\n)', va, t)
    u = u.replace('#include <chrono>\n', '#include <chrono>\n#include <mutex>\n', 1)
    if '#include <mutex>' not in u: u = u.replace('#include <rex/dbg.h>', '#include <mutex>\n#include <rex/dbg.h>', 1)
    dau = '''
// Me 24/12/2026: nhieu luong game goi GetState/SetState cung luc, ca hai cung dung lai devices_
// -> giai phong bo nho hai lan (vang 2345-0102, hay gap khi tay cam roi may). Khoa de quy chung.
static std::recursive_mutex& KhoaTayCam() { static std::recursive_mutex k; return k; }
'''
    i = u.index('}  // namespace\n', u.index('kSyntheticOrdinal') if 'kSyntheticOrdinal' in u else 0) + len('}  // namespace\n') if 'kSyntheticOrdinal' in u else u.index('InputSystem::InputSystem')
    u = u[:i] + dau + '\n' + u[i:]
    shutil.copy2(f, f + '.bak-20261224k'); open(f, 'w').write(u); print('  khoa:', ten)
