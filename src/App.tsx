import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const MAROON = '#B71C1C'
const GOLD = '#D4AF37'
const ARCH = '#1793D1'
const GREEN = '#00C853'
const DARK = '#0D1117'
const WINE_COLOR = '#8B0000'
const GITHUB_COLOR = '#238636'
const DOCKER_COLOR = '#0DB7ED'

type Tab = 'intro' | 'method1' | 'method2' | 'method3' | 'test'

function CopyBlock({ code, label, lang = 'bash' }: { code: string; label?: string; lang?: string }) {
  const [copied, setCopied] = useState(false)
  return (
    <div className="rounded-xl overflow-hidden my-3" style={{ border: '1px solid #30363D' }}>
      <div className="flex items-center justify-between px-4 py-2" style={{ background: '#161B22' }}>
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full" style={{ background: '#FF5F57' }} />
          <span className="w-2.5 h-2.5 rounded-full" style={{ background: '#FEBC2E' }} />
          <span className="w-2.5 h-2.5 rounded-full" style={{ background: '#28C840' }} />
          {label && <span className="ml-3 text-xs font-mono" style={{ color: '#8B949E' }}>{label}</span>}
          {lang && <span className="ml-2 text-xs px-2 py-0.5 rounded" style={{ background: '#21262D', color: '#58A6FF' }}>{lang}</span>}
        </div>
        <button
          onClick={() => { navigator.clipboard.writeText(code); setCopied(true); setTimeout(() => setCopied(false), 2000) }}
          className="text-xs px-3 py-1 rounded-lg font-bold transition-all flex items-center gap-1"
          style={{ background: copied ? '#238636' : '#21262D', color: copied ? '#fff' : '#8B949E' }}>
          {copied ? '✓ Ho Gaya!' : '📋 Copy Karo'}
        </button>
      </div>
      <pre className="p-4 text-sm overflow-x-auto leading-7 select-all"
        style={{ background: DARK, color: '#E6EDF3', fontFamily: 'JetBrains Mono, Fira Code, Consolas, monospace', margin: 0 }}>
        <code>{code}</code>
      </pre>
    </div>
  )
}

function Step({ n, title, color = MAROON, children, tag }: {
  n: string | number; title: string; color?: string; children: React.ReactNode; tag?: string
}) {
  return (
    <motion.div initial={{ opacity: 0, x: -20 }} whileInView={{ opacity: 1, x: 0 }}
      viewport={{ once: true }} transition={{ duration: 0.3 }}
      className="rounded-2xl overflow-hidden mb-6"
      style={{ border: `1px solid ${color}55`, boxShadow: `0 2px 12px ${color}15` }}>
      <div className="flex items-center gap-4 px-5 py-4" style={{ background: color }}>
        <span className="text-white font-black text-2xl w-8 text-center leading-none">{n}</span>
        <span className="text-white font-bold text-base flex-1">{title}</span>
        {tag && <span className="text-xs font-bold px-3 py-1 rounded-full" style={{ background: 'rgba(255,255,255,0.2)', color: '#fff' }}>{tag}</span>}
      </div>
      <div className="p-5" style={{ background: '#fff' }}>{children}</div>
    </motion.div>
  )
}

function Alert({ type, children }: { type: 'warn' | 'info' | 'success' | 'error'; children: React.ReactNode }) {
  const cfg = {
    warn:    { bg: '#FFF8E1', border: GOLD,     icon: '⚠️', color: '#5D4037' },
    info:    { bg: '#E3F2FD', border: '#1565C0', icon: 'ℹ️', color: '#1565C0' },
    success: { bg: '#E8F5E9', border: GREEN,     icon: '✅', color: '#1B5E20' },
    error:   { bg: '#FFEBEE', border: MAROON,    icon: '❌', color: '#B71C1C' },
  }[type]
  return (
    <div className="rounded-xl p-4 my-3 flex gap-3" style={{ background: cfg.bg, border: `1.5px solid ${cfg.border}` }}>
      <span className="text-xl flex-shrink-0">{cfg.icon}</span>
      <div className="text-sm leading-relaxed" style={{ color: cfg.color }}>{children}</div>
    </div>
  )
}

function MethodCard({ icon, title, sub, pros, cons, difficulty, time, recommended, color, onClick }:
  { icon: string; title: string; sub: string; pros: string[]; cons: string[]; difficulty: string; time: string; recommended?: boolean; color: string; onClick: () => void }) {
  return (
    <motion.div whileHover={{ scale: 1.02, y: -4 }} whileTap={{ scale: 0.98 }}
      onClick={onClick} className="rounded-2xl overflow-hidden cursor-pointer"
      style={{ border: `2px solid ${recommended ? GOLD : color}`, boxShadow: recommended ? `0 4px 24px ${GOLD}44` : '0 2px 8px #0002' }}>
      {recommended && (
        <div className="text-center py-1.5 text-xs font-black" style={{ background: GOLD, color: '#1A1A1A' }}>
          ⭐ SABSE BEST TARIKA — RECOMMENDED
        </div>
      )}
      <div className="px-5 py-4" style={{ background: color }}>
        <div className="flex items-center gap-3">
          <span className="text-3xl">{icon}</span>
          <div>
            <div className="text-white font-black text-base">{title}</div>
            <div className="text-xs opacity-80 text-white">{sub}</div>
          </div>
        </div>
      </div>
      <div className="p-5" style={{ background: '#fff' }}>
        <div className="flex gap-3 mb-4">
          <span className="text-xs px-2 py-1 rounded-full font-bold" style={{ background: '#F5F5F5', color: '#555' }}>
            ⏱ {time}
          </span>
          <span className="text-xs px-2 py-1 rounded-full font-bold" style={{ background: '#F5F5F5', color: '#555' }}>
            💪 {difficulty}
          </span>
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <div className="text-xs font-bold mb-1" style={{ color: GREEN }}>✅ Fayde</div>
            {pros.map((p, i) => <div key={i} className="text-xs mb-1" style={{ color: '#444' }}>• {p}</div>)}
          </div>
          <div>
            <div className="text-xs font-bold mb-1" style={{ color: MAROON }}>❌ Dikkat</div>
            {cons.map((c, i) => <div key={i} className="text-xs mb-1" style={{ color: '#444' }}>• {c}</div>)}
          </div>
        </div>
        <div className="mt-4 text-center text-sm font-bold py-2 rounded-lg text-white" style={{ background: color }}>
          Yeh Method Dekhao →
        </div>
      </div>
    </motion.div>
  )
}

function IntroTab({ setTab }: { setTab: (t: Tab) => void }) {
  return (
    <div>
      {/* Hero */}
      <div className="rounded-2xl overflow-hidden mb-8 shadow-xl">
        <div className="px-8 py-8" style={{ background: `linear-gradient(135deg, #0D1117 0%, #1A1A2E 60%, #16213E 100%)` }}>
          <div className="flex items-center gap-4 mb-4">
            <span className="text-5xl">🪟</span>
            <div>
              <h1 className="text-2xl font-black text-white">BlackArch Se Windows .EXE Banana</h1>
              <p className="text-sm mt-1" style={{ color: ARCH }}>Linux pe build karo → Windows pe chalao</p>
            </div>
          </div>
          <p className="text-sm leading-relaxed" style={{ color: '#AAA' }}>
            Bhai, seedha baat — <strong style={{ color: GOLD }}>PyInstaller directly cross-compile nahi karta</strong> Linux se Windows ke liye.
            Lekin <strong style={{ color: GREEN }}>3 solid methods</strong> hain jisse tu BlackArch pe hi Windows .exe bana sakta hai.
            Sabse easy hai <strong style={{ color: GOLD }}>GitHub Actions</strong> — free hai, 10 minute mein .exe ready!
          </p>
        </div>
        <div className="grid grid-cols-3 divide-x" style={{ background: '#161B22', borderTop: `1px solid #30363D` }}>
          {[
            { icon: '🍷', label: 'Method 1', desc: 'Wine + Windows Python' },
            { icon: '🐙', label: 'Method 2', desc: 'GitHub Actions (Free)' },
            { icon: '🐳', label: 'Method 3', desc: 'Docker + Wine' },
          ].map((m, i) => (
            <div key={i} className="px-4 py-3 text-center">
              <div className="text-2xl">{m.icon}</div>
              <div className="text-xs font-bold mt-1" style={{ color: GOLD }}>{m.label}</div>
              <div className="text-xs" style={{ color: '#666' }}>{m.desc}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Method cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-8">
        <MethodCard
          icon="🐙" title="GitHub Actions" sub="Cloud pe Windows build"
          pros={['100% Free', 'Seedha .exe download', 'No setup needed', 'Sabse reliable']}
          cons={['GitHub account chahiye', 'Internet chahiye', 'Har build 5-8 min']}
          difficulty="Aasaan" time="10 min setup" recommended
          color={GITHUB_COLOR} onClick={() => setTab('method2')} />
        <MethodCard
          icon="🍷" title="Wine Method" sub="Linux pe hi Windows env"
          pros={['Sab kuch local', 'No internet (after setup)', 'Full control']}
          cons={['Setup complex hai', 'Wine bugs ho sakte', '2-3 GB disk space']}
          difficulty="Medium" time="30-60 min"
          color={WINE_COLOR} onClick={() => setTab('method1')} />
        <MethodCard
          icon="🐳" title="Docker Method" sub="Container mein build"
          pros={['Clean environment', 'Reproducible', 'One command']}
          cons={['Docker install karna', '3-4 GB image size', 'Slow first run']}
          difficulty="Medium" time="20 min"
          color={DOCKER_COLOR} onClick={() => setTab('method3')} />
      </div>

      <Alert type="info">
        <strong>Meri Salah:</strong> Pehle <strong>Method 2 (GitHub Actions)</strong> try karo — bilkul free hai, sabse aasaan hai,
        aur 100% working .exe deta hai. Agar GitHub nahi use karna to <strong>Method 1 (Wine)</strong> karo.
      </Alert>
    </div>
  )
}

function Method1Tab() {
  return (
    <div>
      <div className="rounded-2xl p-5 mb-6" style={{ background: '#1A0000', border: `2px solid ${WINE_COLOR}` }}>
        <div className="flex items-center gap-3">
          <span className="text-4xl">🍷</span>
          <div>
            <div className="font-black text-xl" style={{ color: '#FF6B6B' }}>Method 1: Wine + Windows Python</div>
            <div className="text-sm" style={{ color: '#AAA' }}>
              Wine ke andar Windows Python install karo → usse PyInstaller chalao → Windows .exe ready!
            </div>
          </div>
        </div>
      </div>

      <Alert type="warn">
        <strong>Pehle padh lo:</strong> Yeh method kaam karta hai lekin thoda complex hai. Wine ke bugs ki wajah se
        kabhi kabhi issues aate hain. Agar stuck ho jao to <strong>Method 2 (GitHub Actions)</strong> use karo.
      </Alert>

      <Step n="1" title="System Prepare Karo + Multilib Enable Karo" color={WINE_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          Wine ke liye <strong>multilib</strong> repository enable karna padta hai (32-bit support ke liye):
        </p>
        <CopyBlock label="Terminal — pacman.conf edit karo" lang="bash" code={`# pacman.conf open karo
sudo nano /etc/pacman.conf

# Yeh lines dhundho aur uncomment karo (# hata do):
# [multilib]
# Include = /etc/pacman.d/mirrorlist

# Hona chahiye aisa:
[multilib]
Include = /etc/pacman.d/mirrorlist

# Save karo: Ctrl+O, Enter, Ctrl+X`} />
        <CopyBlock label="Terminal — Update karo" lang="bash" code={`sudo pacman -Syu`} />
      </Step>

      <Step n="2" title="Wine Install Karo" color={WINE_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Wine aur required packages install karo
sudo pacman -S wine wine-gecko wine-mono winetricks

# Verify karo
wine --version
# Output: wine-9.x.x (ya similar)`} />
        <Alert type="info">
          <strong>wine-gecko:</strong> Browser engine (Python installer ke liye chahiye)<br />
          <strong>wine-mono:</strong> .NET support<br />
          <strong>winetricks:</strong> Extra Windows components install karne ka tool
        </Alert>
      </Step>

      <Step n="3" title="64-bit Wine Prefix Banao" color={WINE_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          Wine prefix ek isolated Windows environment hota hai. Python 3.11 ke liye <strong>64-bit prefix</strong> chahiye:
        </p>
        <CopyBlock label="Terminal" lang="bash" code={`# 64-bit Wine prefix banao
WINEPREFIX=~/.wine-python64 WINEARCH=win64 wineboot --init

# Thoda wait karo — Wine Windows environment setup karega
# Kuch dialogs aa sakte hain — OK/Install click karo`} />
      </Step>

      <Step n="4" title="Windows Python 3.11 Download Karo" color={WINE_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Python 3.11.9 Windows 64-bit installer download karo
cd ~/Downloads
wget https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe

# Confirm download hua
ls -lh python-3.11.9-amd64.exe`} />
        <Alert type="info">
          Agar <code>wget</code> se nahi hua to browser mein yeh URL kholo aur manually download karo:<br />
          <code>https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe</code>
        </Alert>
      </Step>

      <Step n="5" title="Wine Mein Python Install Karo" color={WINE_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Python installer Wine mein chalao
WINEPREFIX=~/.wine-python64 wine ~/Downloads/python-3.11.9-amd64.exe`} />
        <p className="text-sm my-3 font-bold" style={{ color: '#333' }}>📋 Installer mein yeh options select karo:</p>
        <div className="rounded-xl overflow-hidden border" style={{ borderColor: '#ddd' }}>
          <div className="px-4 py-2 font-bold text-sm text-white" style={{ background: WINE_COLOR }}>Python Installer Steps</div>
          <div className="p-4 space-y-2">
            {[
              ['✅', 'Add Python to PATH', 'ZAROORI hai — check karo!'],
              ['✅', 'Install for all users', 'Recommended'],
              ['🖱️', 'Customize installation', 'Click karo'],
              ['✅', 'pip', 'Check karo'],
              ['✅', 'tcl/tk and IDLE', 'Check karo'],
              ['🖱️', 'Install', 'Click karo aur wait karo'],
            ].map(([icon, label, note], i) => (
              <div key={i} className="flex items-center gap-3 p-2 rounded" style={{ background: '#F8F8F8' }}>
                <span className="text-lg">{icon}</span>
                <span className="font-bold text-sm" style={{ color: '#333' }}>{label}</span>
                <span className="text-xs" style={{ color: '#888' }}>— {note}</span>
              </div>
            ))}
          </div>
        </div>
      </Step>

      <Step n="6" title="Wine Python Verify Karo" color={WINE_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Python kaam kar raha hai check karo
WINEPREFIX=~/.wine-python64 wine ~/.wine-python64/drive_c/Python311/python.exe --version
# Output: Python 3.11.9

# pip check karo
WINEPREFIX=~/.wine-python64 wine ~/.wine-python64/drive_c/Python311/python.exe -m pip --version`} />
        <Alert type="success">
          Python version output aaye to sab sahi hai! Aage badho.
        </Alert>
      </Step>

      <Step n="7" title="Wine Python Mein Packages Install Karo" color={WINE_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          Ab Wine ke Windows Python mein saare required packages install karo:
        </p>
        <CopyBlock label="Terminal" lang="bash" code={`# Shortcut banao (baar baar likhna na pade)
alias winepython='WINEPREFIX=~/.wine-python64 wine ~/.wine-python64/drive_c/Python311/python.exe'

# Packages install karo
winepython -m pip install --upgrade pip
winepython -m pip install customtkinter==5.2.2
winepython -m pip install openpyxl==3.1.2
winepython -m pip install reportlab==4.1.0
winepython -m pip install Pillow==10.3.0
winepython -m pip install pyinstaller

# Ya ek saath:
winepython -m pip install customtkinter==5.2.2 openpyxl==3.1.2 reportlab==4.1.0 Pillow==10.3.0 pyinstaller`} />
        <Alert type="warn">
          Yeh process slow hogi — har package download + install hogi. 10-15 minute lag sakte hain. Wait karo!
        </Alert>
      </Step>

      <Step n="8" title="Project Folder Wine Ko Accessible Banao" color={WINE_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Wine ke andar project folder accessible hai /home/ se
# Maan lo project yahan hai:
# /home/blackarch/Desktop/AnanyaVideoLabManager/

# Wine mein Z: drive poori Linux filesystem hai
# To path hoga: Z:\\home\\blackarch\\Desktop\\AnanyaVideoLabManager

# Pehle project folder mein jao
cd ~/Desktop/AnanyaVideoLabManager

# Confirm karo
ls main.py  # Dikhna chahiye`} />
      </Step>

      <Step n="9" title="🎯 EXE Build Karo!" color={WINE_COLOR} tag="MAIN STEP">
        <CopyBlock label="Terminal — Project folder mein se chalao" lang="bash" code={`# Project folder mein jao
cd ~/Desktop/AnanyaVideoLabManager

# Build command (copy-paste karo pura)
WINEPREFIX=~/.wine-python64 wine \
  ~/.wine-python64/drive_c/Python311/Scripts/pyinstaller.exe \
  --onefile \
  --windowed \
  --name "AnanyaVideoLabManager" \
  --hidden-import customtkinter \
  --hidden-import PIL \
  --hidden-import PIL.Image \
  --hidden-import PIL.ImageTk \
  --hidden-import reportlab \
  --hidden-import reportlab.lib \
  --hidden-import reportlab.lib.pagesizes \
  --hidden-import reportlab.platypus \
  --hidden-import reportlab.lib.styles \
  --hidden-import reportlab.lib.colors \
  --hidden-import openpyxl \
  --hidden-import sqlite3 \
  --hidden-import tkinter \
  --hidden-import tkinter.filedialog \
  --collect-all customtkinter \
  --collect-all PIL \
  --noconfirm \
  main.py`} />
        <Alert type="warn">
          Build mein <strong>5-15 minute</strong> lag sakte hain. Terminal mein bahut saari lines aayengi — normal hai. Band mat karo!
        </Alert>
        <Alert type="success">
          Build complete hone ke baad EXE yahan milega:<br />
          <code>~/Desktop/AnanyaVideoLabManager/dist/AnanyaVideoLabManager.exe</code>
        </Alert>
        <CopyBlock label="EXE check karo" lang="bash" code={`ls -lh dist/AnanyaVideoLabManager.exe
# Output: -rwxr-xr-x 1 user user 45M AnanyaVideoLabManager.exe`} />
      </Step>

      <Step n="10" title="Wine Mein Test Karo (Optional)" color={WINE_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Wine mein EXE test karo
WINEPREFIX=~/.wine-python64 wine dist/AnanyaVideoLabManager.exe`} />
        <Alert type="info">
          Wine mein test karna optional hai. <strong>Asli test Windows machine pe karo</strong> — "Test Karo" tab dekho.
        </Alert>
      </Step>
    </div>
  )
}

function Method2Tab() {
  return (
    <div>
      <div className="rounded-2xl p-5 mb-6" style={{ background: '#0D1117', border: `2px solid ${GITHUB_COLOR}` }}>
        <div className="flex items-center gap-3">
          <span className="text-4xl">🐙</span>
          <div>
            <div className="font-black text-xl" style={{ color: '#3FB950' }}>Method 2: GitHub Actions (SABSE AASAAN) ⭐</div>
            <div className="text-sm" style={{ color: '#AAA' }}>
              GitHub ke free Windows server pe build hoga → seedha .exe download karo
            </div>
          </div>
        </div>
      </div>

      <Alert type="success">
        <strong>Yeh method kyun best hai?</strong> GitHub ka free Windows server use hota hai — tu sirf code push karta hai,
        woh automatically .exe banata hai aur download ke liye ready karta hai. <strong>Zero setup, 100% free!</strong>
      </Alert>

      <Step n="1" title="GitHub Account Banao (Agar Nahi Hai)" color={GITHUB_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          <strong>github.com</strong> pe jao → Sign up karo → Free account banao.
          Email verify karo.
        </p>
        <Alert type="info">
          GitHub account pehle se hai? Seedha Step 2 pe jao.
        </Alert>
      </Step>

      <Step n="2" title="Git Install Karo + Config Karo" color={GITHUB_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Git install karo
sudo pacman -S git

# Apna naam aur email set karo
git config --global user.name "Tera Naam"
git config --global user.email "tera@email.com"

# Verify karo
git --version`} />
      </Step>

      <Step n="3" title="GitHub Pe New Repository Banao" color={GITHUB_COLOR}>
        <div className="rounded-xl overflow-hidden border mb-3" style={{ borderColor: '#ddd' }}>
          <div className="px-4 py-2 font-bold text-sm text-white" style={{ background: GITHUB_COLOR }}>GitHub Pe Steps:</div>
          <div className="p-4 space-y-2">
            {[
              '1. github.com pe login karo',
              '2. Top-right "+" button → "New repository" click karo',
              '3. Repository name: AnanyaVideoLabManager',
              '4. Private select karo (code safe rahega)',
              '5. "Create repository" click karo',
              '6. Repository URL copy karo (HTTPS wala)',
            ].map((s, i) => (
              <div key={i} className="flex items-center gap-2 text-sm" style={{ color: '#444' }}>
                <span style={{ color: GITHUB_COLOR }}>▸</span> {s}
              </div>
            ))}
          </div>
        </div>
      </Step>

      <Step n="4" title="GitHub Actions Workflow File Banao" color={GITHUB_COLOR} tag="IMPORTANT">
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          Project folder mein yeh folder structure banao aur file create karo:
        </p>
        <CopyBlock label="Terminal — Folder banao" lang="bash" code={`cd ~/Desktop/AnanyaVideoLabManager
mkdir -p .github/workflows`} />
        <p className="text-sm my-3 font-bold" style={{ color: '#333' }}>
          Ab yeh file banao: <code>.github/workflows/build-windows.yml</code>
        </p>
        <CopyBlock label=".github/workflows/build-windows.yml — COPY KARO" lang="yaml" code={`name: Build Windows EXE

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:  # Manual trigger bhi kar sako

jobs:
  build-windows:
    runs-on: windows-latest    # GitHub ka Windows Server use hoga

    steps:
    # Step 1: Code checkout
    - name: Checkout Code
      uses: actions/checkout@v4

    # Step 2: Python setup
    - name: Setup Python 3.11
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'

    # Step 3: Packages install
    - name: Install Dependencies
      run: |
        python -m pip install --upgrade pip
        pip install customtkinter==5.2.2
        pip install openpyxl==3.1.2
        pip install reportlab==4.1.0
        pip install Pillow==10.3.0
        pip install pyinstaller

    # Step 4: Icon banao
    - name: Create Icon
      run: python create_icon.py
      continue-on-error: true   # Icon fail ho to bhi build chale

    # Step 5: EXE build karo
    - name: Build Windows EXE
      run: |
        pyinstaller --onefile --windowed \`
          --name "AnanyaVideoLabManager" \`
          --hidden-import customtkinter \`
          --hidden-import PIL \`
          --hidden-import PIL.Image \`
          --hidden-import PIL.ImageTk \`
          --hidden-import reportlab \`
          --hidden-import reportlab.lib \`
          --hidden-import reportlab.lib.pagesizes \`
          --hidden-import reportlab.platypus \`
          --hidden-import reportlab.lib.styles \`
          --hidden-import reportlab.lib.colors \`
          --hidden-import openpyxl \`
          --hidden-import sqlite3 \`
          --hidden-import tkinter \`
          --hidden-import tkinter.filedialog \`
          --collect-all customtkinter \`
          --collect-all PIL \`
          --noconfirm \`
          main.py

    # Step 6: EXE upload karo (download ke liye)
    - name: Upload EXE Artifact
      uses: actions/upload-artifact@v4
      with:
        name: AnanyaVideoLabManager-Windows-EXE
        path: dist/AnanyaVideoLabManager.exe
        retention-days: 30    # 30 din tak download available

    # Step 7: Build info
    - name: Build Complete
      run: |
        echo "EXE Size:"
        dir dist\\AnanyaVideoLabManager.exe`} />
        <Alert type="warn">
          <strong>YAML indentation (spaces) bilkul sahi honi chahiye!</strong> Copy-paste karo — manually mat likhna.
          YAML mein tabs nahi, sirf spaces use hoti hain.
        </Alert>
      </Step>

      <Step n="5" title="Code GitHub Pe Push Karo" color={GITHUB_COLOR}>
        <CopyBlock label="Terminal — Project folder mein se" lang="bash" code={`cd ~/Desktop/AnanyaVideoLabManager

# Git initialize karo
git init

# Saari files add karo
git add .

# .gitignore banao (unnecessary files exclude karne ke liye)
cat > .gitignore << 'EOF'
__pycache__/
*.pyc
*.pyo
venv/
dist/
build/
*.spec
data.db
receipts/
exports/
EOF

# Commit karo
git add .gitignore
git commit -m "Initial commit - Ananya Video Lab Manager"

# GitHub repository se connect karo
# (apna username aur repo name daalo)
git remote add origin https://github.com/TERA_USERNAME/AnanyaVideoLabManager.git

# Push karo
git branch -M main
git push -u origin main`} />
        <Alert type="info">
          <strong>TERA_USERNAME</strong> ki jagah apna GitHub username daalo.<br />
          Push karte time GitHub username aur password maangega — password ki jagah <strong>Personal Access Token</strong> use karo.
        </Alert>
        <p className="text-sm mt-3 mb-2 font-bold" style={{ color: '#333' }}>Personal Access Token kaise banate hain:</p>
        <div className="rounded-xl p-4" style={{ background: '#F8F8F8', border: '1px solid #ddd' }}>
          {[
            'GitHub.com → Settings (top-right avatar)',
            'Developer Settings (sidebar bottom)',
            'Personal Access Tokens → Tokens (classic)',
            '"Generate new token (classic)" click karo',
            'Note: "AnanyaVideoLab Build" likho',
            '"repo" checkbox select karo',
            '"Generate token" click karo',
            'Token copy karo (sirf ek baar dikhega!)',
            'Push ke time password ki jagah yeh token daalo',
          ].map((s, i) => (
            <div key={i} className="flex gap-2 text-sm py-1" style={{ color: '#444' }}>
              <span className="font-bold" style={{ color: GITHUB_COLOR }}>{i + 1}.</span> {s}
            </div>
          ))}
        </div>
      </Step>

      <Step n="6" title="Build Status Check Karo" color={GITHUB_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          Push karne ke baad GitHub automatically build shuru kar deta hai:
        </p>
        <div className="rounded-xl p-4 mb-3" style={{ background: '#F8F8F8', border: '1px solid #ddd' }}>
          {[
            'github.com/TERA_USERNAME/AnanyaVideoLabManager pe jao',
            '"Actions" tab click karo (top menu mein)',
            '"Build Windows EXE" workflow dikhega',
            'Yellow circle = Running, Green ✓ = Success, Red ✗ = Failed',
            'Click karo workflow pe details dekhne ke liye',
          ].map((s, i) => (
            <div key={i} className="flex gap-2 text-sm py-1" style={{ color: '#444' }}>
              <span className="font-bold" style={{ color: GITHUB_COLOR }}>{i + 1}.</span> {s}
            </div>
          ))}
        </div>
        <Alert type="info">
          Build complete hone mein <strong>5-10 minute</strong> lagte hain. Wait karo.
        </Alert>
      </Step>

      <Step n="7" title="🎉 EXE Download Karo!" color={GITHUB_COLOR} tag="FINAL STEP">
        <div className="rounded-xl overflow-hidden border mb-4" style={{ borderColor: GITHUB_COLOR }}>
          <div className="px-4 py-2 font-bold text-sm text-white" style={{ background: GITHUB_COLOR }}>
            EXE Download Kaise Karo:
          </div>
          <div className="p-4 space-y-2">
            {[
              ['1.', 'Actions tab mein successful build pe click karo'],
              ['2.', 'Neeche scroll karo "Artifacts" section tak'],
              ['3.', '"AnanyaVideoLabManager-Windows-EXE" pe click karo'],
              ['4.', 'ZIP download hoga — extract karo'],
              ['5.', 'AnanyaVideoLabManager.exe milega!'],
              ['6.', 'Windows machine pe copy karo aur double-click se chalao'],
            ].map(([n, s], i) => (
              <div key={i} className="flex gap-3 items-start p-2 rounded" style={{ background: '#F8F8F8' }}>
                <span className="font-black text-sm" style={{ color: GITHUB_COLOR }}>{n}</span>
                <span className="text-sm" style={{ color: '#444' }}>{s}</span>
              </div>
            ))}
          </div>
        </div>
        <Alert type="success">
          <strong>Ho Gaya! 🎉</strong> Tera Windows .exe ready hai! Kisi bhi Windows 10/11 machine pe seedha chalega —
          Python install karne ki zaroorat nahi.
        </Alert>
      </Step>

      <Step n="⚡" title="Dobara Build Karna (Code Change Ke Baad)" color={GITHUB_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>
          Jab bhi code change karo aur naya .exe chahiye:
        </p>
        <CopyBlock label="Terminal" lang="bash" code={`cd ~/Desktop/AnanyaVideoLabManager

# Changes add karo
git add .
git commit -m "Update: kya change kiya"
git push

# GitHub automatically naya build start karega!
# 5-10 min mein naya .exe ready`} />
      </Step>
    </div>
  )
}

function Method3Tab() {
  return (
    <div>
      <div className="rounded-2xl p-5 mb-6" style={{ background: '#001F2E', border: `2px solid ${DOCKER_COLOR}` }}>
        <div className="flex items-center gap-3">
          <span className="text-4xl">🐳</span>
          <div>
            <div className="font-black text-xl" style={{ color: DOCKER_COLOR }}>Method 3: Docker + Wine</div>
            <div className="text-sm" style={{ color: '#AAA' }}>
              Pre-built Docker image use karo jo Wine + Windows Python already setup hai
            </div>
          </div>
        </div>
      </div>

      <Alert type="info">
        Yeh method <strong>cdrx/docker-pyinstaller</strong> image use karta hai — ek ready-made container jisme
        Wine + Windows Python + PyInstaller sab pehle se installed hai.
      </Alert>

      <Step n="1" title="Docker Install Karo" color={DOCKER_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Docker install karo
sudo pacman -S docker

# Docker service start karo
sudo systemctl start docker
sudo systemctl enable docker

# Apne user ko docker group mein add karo (sudo na lagana pade)
sudo usermod -aG docker $USER

# LOG OUT aur LOG IN karo (group apply hone ke liye)
# Ya yeh chalao:
newgrp docker

# Verify karo
docker --version`} />
      </Step>

      <Step n="2" title="Docker Image Pull Karo" color={DOCKER_COLOR}>
        <CopyBlock label="Terminal" lang="bash" code={`# Windows 64-bit build ke liye image pull karo
docker pull cdrx/pyinstaller-windows:python3

# Image size ~3-4 GB hai — thoda time lagega
# Check karo
docker images | grep pyinstaller`} />
        <Alert type="warn">
          First time pull mein 3-4 GB download hoga. Good internet chahiye.
        </Alert>
      </Step>

      <Step n="3" title="🎯 EXE Build Karo — Ek Command!" color={DOCKER_COLOR} tag="MAIN STEP">
        <CopyBlock label="Terminal — Project folder mein se chalao" lang="bash" code={`# Project folder mein jao
cd ~/Desktop/AnanyaVideoLabManager

# EXE build karo (ek hi command!)
docker run --rm \
  -v "$(pwd):/src/" \
  cdrx/pyinstaller-windows:python3 \
  "pip install customtkinter==5.2.2 openpyxl==3.1.2 reportlab==4.1.0 Pillow==10.3.0 && \
   pyinstaller --onefile --windowed \
     --name AnanyaVideoLabManager \
     --hidden-import customtkinter \
     --hidden-import PIL \
     --hidden-import reportlab \
     --hidden-import openpyxl \
     --hidden-import sqlite3 \
     --hidden-import tkinter \
     --collect-all customtkinter \
     --collect-all PIL \
     --noconfirm main.py"`} />
        <Alert type="success">
          Build complete hone ke baad EXE yahan milega:<br />
          <code>~/Desktop/AnanyaVideoLabManager/dist/windows/AnanyaVideoLabManager.exe</code>
        </Alert>
        <CopyBlock label="Check karo" lang="bash" code={`ls -lh dist/windows/AnanyaVideoLabManager.exe`} />
      </Step>

      <Step n="4" title="Alternative: Custom Dockerfile (Agar Above Fail Ho)" color={DOCKER_COLOR}>
        <p className="text-sm mb-3" style={{ color: '#555' }}>Khud ka Dockerfile banao:</p>
        <CopyBlock label="Dockerfile" lang="dockerfile" code={`FROM tobix/pywine:3.11

WORKDIR /app
COPY . .

RUN pip install customtkinter==5.2.2 openpyxl==3.1.2 reportlab==4.1.0 Pillow==10.3.0 pyinstaller

RUN pyinstaller --onefile --windowed \\
    --name AnanyaVideoLabManager \\
    --hidden-import customtkinter \\
    --hidden-import PIL \\
    --hidden-import reportlab \\
    --hidden-import openpyxl \\
    --hidden-import sqlite3 \\
    --hidden-import tkinter \\
    --collect-all customtkinter \\
    --collect-all PIL \\
    --noconfirm main.py

CMD ["echo", "Build complete! Check dist/ folder"]`} />
        <CopyBlock label="Terminal" lang="bash" code={`# Build Docker image
docker build -t ananya-builder .

# Run karke EXE nikalo
docker run --rm -v "$(pwd)/dist:/app/dist" ananya-builder

# EXE check karo
ls dist/AnanyaVideoLabManager.exe`} />
      </Step>
    </div>
  )
}

function TestTab() {
  return (
    <div>
      <div className="rounded-2xl p-5 mb-6" style={{ background: '#0D1117', border: `2px solid ${GREEN}` }}>
        <div className="font-black text-xl mb-1" style={{ color: GREEN }}>🪟 Windows Pe EXE Test Kaise Karo</div>
        <div className="text-sm" style={{ color: '#888' }}>EXE ban gaya — ab Windows pe chalane ka tarika</div>
      </div>

      <Step n="1" title="EXE Windows Pe Copy Karo" color={GREEN}>
        <div className="space-y-3">
          {[
            { icon: '💾', method: 'USB Drive', desc: 'EXE ko USB mein copy karo → Windows PC mein lagao → run karo' },
            { icon: '📧', method: 'WhatsApp/Telegram', desc: 'EXE file WhatsApp Desktop se bhejo (100MB tak)' },
            { icon: '☁️', method: 'Google Drive', desc: 'Drive pe upload karo → Windows PC se download karo' },
            { icon: '🌐', method: 'Network Share', desc: 'Same network pe ho to shared folder se copy karo' },
          ].map((m, i) => (
            <div key={i} className="flex items-center gap-4 p-3 rounded-xl" style={{ background: '#F8F8F8', border: '1px solid #eee' }}>
              <span className="text-2xl">{m.icon}</span>
              <div>
                <div className="font-bold text-sm" style={{ color: '#333' }}>{m.method}</div>
                <div className="text-xs" style={{ color: '#777' }}>{m.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </Step>

      <Step n="2" title="Windows Pe Pehli Baar Chalao" color={GREEN}>
        <Alert type="warn">
          <strong>Windows SmartScreen Warning aayega!</strong> Yeh normal hai unsigned EXE ke liye.
          Ghabrao mat — neeche fix hai.
        </Alert>
        <p className="text-sm mb-3 font-bold" style={{ color: '#333' }}>SmartScreen bypass kaise karo:</p>
        <div className="rounded-xl overflow-hidden border" style={{ borderColor: '#ddd' }}>
          {[
            ['1.', 'EXE pe Right-click karo'],
            ['2.', '"Properties" click karo'],
            ['3.', '"General" tab mein neeche "Security" section dekho'],
            ['4.', '"Unblock" checkbox check karo'],
            ['5.', '"Apply" → "OK" click karo'],
            ['6.', 'Ab double-click se chalao'],
          ].map(([n, s], i) => (
            <div key={i} className="flex gap-3 px-4 py-2.5 items-center" style={{ background: i % 2 === 0 ? '#fff' : '#F8F8F8', borderBottom: '1px solid #eee' }}>
              <span className="font-black text-sm w-6" style={{ color: GREEN }}>{n}</span>
              <span className="text-sm" style={{ color: '#444' }}>{s}</span>
            </div>
          ))}
        </div>
        <Alert type="info">
          Ya: EXE pe double-click → "More info" click karo → "Run anyway" click karo
        </Alert>
      </Step>

      <Step n="3" title="Pehli Baar Slow Startup — Normal Hai!" color={GREEN}>
        <Alert type="warn">
          <strong>Pehli baar 10-30 second lag sakte hain</strong> window aane mein. Yeh PyInstaller EXE ka normal behavior hai —
          woh temporary folder mein files extract karta hai. Dobara chalane pe fast hoga.
        </Alert>
        <div className="rounded-xl p-4 mt-3" style={{ background: '#E8F5E9', border: `1px solid ${GREEN}` }}>
          <div className="font-bold text-sm mb-2" style={{ color: '#1B5E20' }}>✅ Sab Sahi Hai Agar:</div>
          <div className="space-y-1">
            {[
              'Ananya Video Lab Manager window khul jaye',
              'Left sidebar mein Dashboard, Customers, Bookings etc. dikhe',
              '3 sample customers pehle se loaded hon',
              'New Booking create kar sako',
              'PDF receipt generate ho jaye (receipts/ folder mein save hogi)',
            ].map((s, i) => (
              <div key={i} className="flex gap-2 text-sm" style={{ color: '#2E7D32' }}>
                <span>✓</span> {s}
              </div>
            ))}
          </div>
        </div>
      </Step>

      <Step n="4" title="Data Files Windows Pe Kahan Hoti Hain" color={GREEN}>
        <div className="space-y-2">
          {[
            { file: 'data.db', loc: 'EXE ke saath wali folder mein', desc: 'Saara database — customers, bookings, sab' },
            { file: 'receipts/', loc: 'EXE folder/receipts/', desc: 'PDF receipts yahan save hongi' },
            { file: 'exports/', loc: 'EXE folder/exports/', desc: 'Excel files yahan save hongi' },
          ].map((d, i) => (
            <div key={i} className="rounded-xl p-3 flex items-start gap-3" style={{ background: '#F8F8F8', border: '1px solid #eee' }}>
              <code className="text-xs font-bold px-2 py-1 rounded" style={{ background: MAROON, color: '#fff' }}>{d.file}</code>
              <div>
                <div className="text-sm font-bold" style={{ color: '#333' }}>{d.loc}</div>
                <div className="text-xs" style={{ color: '#888' }}>{d.desc}</div>
              </div>
            </div>
          ))}
        </div>
        <Alert type="warn">
          <strong>EXE ko C:\Program Files\ mein mat rakho</strong> — wahan write permission nahi hoti aur data.db nahi ban payega!<br />
          <strong>Best location:</strong> Desktop pe ek folder banao jaise <code>C:\AnanyaVideoLab\</code> ya <code>Documents\AnanyaVideoLab\</code>
        </Alert>
      </Step>

      <Step n="5" title="Common Windows Errors" color={MAROON}>
        <div className="space-y-3">
          {[
            {
              err: 'Window nahi khula / crash ho gaya',
              fix: 'EXE ko Desktop pe rakho, C:\\Program Files se nahi chalao. Antivirus temporarily off karo.',
              color: '#D32F2F'
            },
            {
              err: '"VCRUNTIME140.dll not found"',
              fix: 'Microsoft Visual C++ Redistributable install karo: https://aka.ms/vs/17/release/vc_redist.x64.exe',
              color: '#E65100'
            },
            {
              err: 'PDF nahi khul raha',
              fix: 'receipts/ folder mein jaake PDF manually kholo. Adobe Reader ya browser se open karo.',
              color: '#1565C0'
            },
            {
              err: 'Antivirus ne delete kar diya',
              fix: 'Windows Defender mein exception add karo: Settings → Virus Protection → Exclusions → Add folder',
              color: '#6A1B9A'
            },
          ].map((e, i) => (
            <div key={i} className="rounded-xl overflow-hidden border" style={{ borderColor: `${e.color}44` }}>
              <div className="px-4 py-2 text-sm font-bold text-white" style={{ background: e.color }}>❌ {e.err}</div>
              <div className="px-4 py-2 text-sm" style={{ color: '#444', background: '#fff' }}>✅ Fix: {e.fix}</div>
            </div>
          ))}
        </div>
      </Step>
    </div>
  )
}

const tabs: { id: Tab; icon: string; label: string; color: string }[] = [
  { id: 'intro',   icon: '🗺️', label: 'Overview',         color: ARCH },
  { id: 'method1', icon: '🍷', label: 'Wine Method',       color: WINE_COLOR },
  { id: 'method2', icon: '🐙', label: 'GitHub Actions ⭐', color: GITHUB_COLOR },
  { id: 'method3', icon: '🐳', label: 'Docker Method',     color: DOCKER_COLOR },
  { id: 'test',    icon: '🪟', label: 'Windows Pe Test',   color: GREEN },
]

export default function App() {
  const [active, setActive] = useState<Tab>('intro')

  const content: Record<Tab, React.ReactNode> = {
    intro:   <IntroTab setTab={setActive} />,
    method1: <Method1Tab />,
    method2: <Method2Tab />,
    method3: <Method3Tab />,
    test:    <TestTab />,
  }

  return (
    <div className="min-h-screen" style={{ background: '#0D1117', fontFamily: '"Segoe UI", system-ui, sans-serif' }}>
      {/* Top bar */}
      <div className="sticky top-0 z-50 shadow-2xl" style={{ background: '#010409', borderBottom: '1px solid #21262D' }}>
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between gap-4 flex-wrap">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg flex items-center justify-center text-lg font-black"
              style={{ background: MAROON }}>🎬</div>
            <div>
              <div className="font-black text-white text-sm">BlackArch → Windows .EXE Guide</div>
              <div className="text-xs" style={{ color: ARCH }}>Ananya Video Lab Manager • Hinglish Guide</div>
            </div>
          </div>
          <div className="flex items-center gap-1 flex-wrap">
            {tabs.map(t => (
              <button key={t.id} onClick={() => setActive(t.id)}
                className="px-3 py-1.5 rounded-lg text-xs font-bold transition-all"
                style={{
                  background: active === t.id ? t.color : '#21262D',
                  color: active === t.id ? '#fff' : '#8B949E',
                  border: active === t.id ? `1px solid ${t.color}` : '1px solid transparent',
                }}>
                {t.icon} {t.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Gold banner */}
      <div className="text-center py-2 text-xs font-bold" style={{ background: GOLD, color: '#1A1A1A' }}>
        ⭐ Sabse Aasaan: GitHub Actions tab dekho — Free hai, 10 min mein .exe ready!
      </div>

      {/* Content */}
      <div className="max-w-4xl mx-auto px-4 py-8">
        <AnimatePresence mode="wait">
          <motion.div key={active}
            initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }} transition={{ duration: 0.2 }}>
            {content[active]}
          </motion.div>
        </AnimatePresence>
      </div>

      {/* Footer */}
      <div className="mt-12 py-6 text-center" style={{ background: '#010409', borderTop: '1px solid #21262D' }}>
        <div className="font-black mb-1" style={{ color: GOLD }}>🎬 Ananya Video Mixing Lab</div>
        <div className="text-xs" style={{ color: '#555' }}>Munger, Bihar • 📞 9204679011 • BlackArch Linux → Windows EXE Guide</div>
      </div>
    </div>
  )
}
