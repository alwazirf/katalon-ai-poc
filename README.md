# Katalon AI Script Generator 🤖

Generate Katalon Studio test scripts otomatis dari Excel menggunakan Ollama (local LLM).

## Arsitektur

```
Excel (test_steps + objects + summary)
        ↓
  Python generate.py
        ↓
  ┌─────────────────────────────────┐
  │  Object Repository (.rs files)  │  ← auto-created
  │  Keywords/keywords/*.groovy     │  ← auto-created
  │  Test Cases/Generated/*.groovy  │  ← auto-created
  │  Test Cases/Generated/*.tc      │  ← auto-created
  └─────────────────────────────────┘
        ↓
  Ollama (llama3.1:8b)
        ↓
  Suggested assertions (bonus)
```

---

## Requirements

- Python 3.x
- Ollama running locally (`ollama serve`)
- Model: `llama3.1:8b` atau `llama3.2:3b`

```bash
pip3 install pandas openpyxl requests
```

---

## Struktur Project

```
katalon-ai-poc/
├── generate.py                    ← main script
├── Data Files/
│   ├── create_excel_template.py   ← buat Excel template
│   └── test_cases.xlsx            ← input (3 sheets)
├── Object Repository/
│   └── Login/
│       ├── Textfield_Login.rs     ← auto-generated
│       ├── Textfield_Password.rs  ← auto-generated
│       └── btn_submit.rs          ← auto-generated
├── Keywords/
│   └── keywords/
│       ├── LoginValidKeywords.groovy     ← auto-generated
│       ├── LoginInvalidKeywords.groovy   ← auto-generated
│       └── LoginEmptyKeywords.groovy     ← auto-generated
└── Test Cases/
    └── Generated/
        ├── TC001_LoginValid.groovy       ← auto-generated
        ├── TC001_LoginValid.tc           ← auto-generated
        ├── TC002_LoginInvalid.groovy     ← auto-generated
        ├── TC002_LoginInvalid.tc         ← auto-generated
        ├── TC003_LoginEmpty.groovy       ← auto-generated
        └── TC003_LoginEmpty.tc           ← auto-generated
```

---

## Format Excel (3 Sheets)

### Sheet 1: `test_steps`
Step-by-step actions per Test Case.

| Kolom | Deskripsi | Contoh |
|---|---|---|
| `TC_ID` | ID unik TC | `TC001` |
| `TC_Name` | Nama TC (jadi nama Keyword class) | `Login_Valid` |
| `Step_No` | Nomor urut step | `1` |
| `Action` | Action yang dilakukan | `setText` |
| `Object_Path` | Path di Object Repository | `Login/Textfield_Login` |
| `Value` | Nilai input | `GlobalVariable.Username` |
| `Expected` | Expected result (dokumentasi) | `Email terisi` |
| `Notes` | Catatan tambahan (opsional) | `Pakai GlobalVariable` |

**Actions yang didukung:**

| Action | Groovy yang di-generate |
|---|---|
| `openBrowser` | `WebUI.openBrowser(GlobalVariable.Url)` |
| `maximizeWindow` | `WebUI.maximizeWindow()` |
| `closeBrowser` | `WebUI.closeBrowser()` |
| `setText` | `WebUI.setText(findTestObject('...'), value)` |
| `click` | `WebUI.click(findTestObject('...'))` |
| `verifyElementPresent` | `WebUI.verifyElementPresent(findTestObject('...'), 5)` |
| `verifyElementText` | `WebUI.verifyElementText(findTestObject('...'), value)` |

### Sheet 2: `objects`
Definisi selector untuk Object Repository.

| Kolom | Deskripsi | Contoh |
|---|---|---|
| `Object_Path` | Path di Object Repository | `Login/Textfield_Login` |
| `Selector_Type` | Tipe selector (gunakan `XPATH`) | `XPATH` |
| `Selector_Value` | Nilai XPATH/selector | `//*[@id='email']` |
| `Description` | Keterangan element | `Email input field` |

> ⚠️ **Penting:** Selalu gunakan `XPATH` di kolom `Selector_Type`. Format BASIC tidak didukung Katalon saat runtime.

### Sheet 3: `summary`
Deskripsi per TC untuk dokumentasi dan Ollama context.

| Kolom | Deskripsi |
|---|---|
| `TC_ID` | ID TC |
| `TC_Name` | Nama TC |
| `Description` | Deskripsi bebas (dipakai Ollama untuk suggest assertions) |
| `Priority` | High / Medium / Low |
| `Status` | Draft / Ready / Done |

---

## Quick Start

### 1. Buat Excel template

```bash
cd "Data Files"
python3 create_excel_template.py
# ✅ Created: .../Data Files/test_cases.xlsx
```

### 2. Edit Excel sesuai kebutuhan

Buka `test_cases.xlsx`, edit sheet `test_steps` dan `objects`.

### 3. Generate scripts

```bash
cd /path/to/katalon-ai-poc
python3 generate.py
```

Output:
```
╔══════════════════════════════════════════════╗
║   Katalon Script Generator  🤖               ║
║   katalon-ai-poc  ×  Ollama (local LLM)      ║
╚══════════════════════════════════════════════╝

📦 Creating Object Repository (.rs files)...
   ✅ Login/Textfield_Login.rs
   ✅ Login/Textfield_Password.rs
   ✅ Login/btn_submit.rs
   📊 3 created, 0 skipped

🧪 Found 3 TC(s): ['TC001', 'TC002', 'TC003']

[1/3] 🔄 TC001: Login_Valid
   ⚙️  Converting steps → Keyword...
   💾 Keywords/keywords/LoginValidKeywords.groovy
   💾 Test Cases/Generated/TC001_LoginValid.groovy
   💾 Test Cases/Generated/TC001_LoginValid.tc
   🤖 Ollama enriching assertions (llama3.1:8b)...
   ⏱  8.3s — 💡 Suggested assertions:
      + WebUI.verifyUrl('https://...')
      + WebUI.verifyElementVisible(findTestObject('...'))
...
🎉 Done! 3 TC(s) generated
```

### 4. Refresh Katalon

```
Klik kanan project di Tests Explorer → Refresh
```

TC akan muncul di `Test Cases/Generated/` dan siap dijalankan.

---

## Options

```bash
# Pakai model berbeda (lebih kecil = lebih cepat)
python3 generate.py --model llama3.2:3b

# Pakai Excel dari path lain
python3 generate.py --excel "/path/to/other.xlsx"
```

---

## Cara Kerja Generate

```
Excel test_steps
      ↓ Python convert (deterministik, 100% akurat)
Keywords/keywords/XxxKeywords.groovy
      ↓
Test Cases/Generated/TCxxx.groovy  ← memanggil keyword
Test Cases/Generated/TCxxx.tc      ← metadata Katalon

Excel objects
      ↓ Python convert
Object Repository/Folder/Object.rs

Excel summary (Description)
      ↓ Ollama (llama3.1:8b)
Suggested additional assertions (ditampilkan di terminal)
```

**Python** handle generate utama — output **konsisten dan deterministik**.  
**Ollama** hanya dipakai untuk **suggest assertions tambahan** berdasarkan deskripsi TC.

---

## Troubleshooting

| Error | Penyebab | Solusi |
|---|---|---|
| `ClassNotFoundException` | Package keyword salah | Pastikan file ada di `Keywords/keywords/` |
| `InvalidSelectorException` | Selector XPATH kosong | Pastikan `Selector_Type = XPATH` di Excel |
| `WebElementNotFoundException` | Element tidak ada di halaman | Cek selector XPATH di browser DevTools |
| `MissingPropertyException` | `.groovy` TC kosong | Hapus dan generate ulang |
| TC kosong di Manual view | Katalon cache | Quit Katalon → hapus `bin/` → reopen |
| Ollama timeout | Model terlalu besar | Gunakan `--model llama3.2:3b` |

---

## Tips

- **Object sudah ada di repo?** Script akan skip (tidak overwrite) — aman untuk re-run.
- **Tambah TC baru?** Cukup tambah baris di Excel → run `generate.py` lagi.
- **Ubah selector?** Hapus `.rs` lama → run `generate.py` lagi.
- **GlobalVariable** — gunakan `GlobalVariable.NamaVar` di kolom `Value` untuk nilai dari profile.

---

## Tech Stack

- **Python 3** — script generator
- **pandas + openpyxl** — baca/tulis Excel
- **Ollama** — local LLM inference
- **llama3.1:8b / llama3.2:3b** — model yang digunakan
- **Katalon Studio** — test automation framework
- **Groovy** — bahasa script Katalon