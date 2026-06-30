#!/usr/bin/env python3
"""
Excel template untuk katalon-ai-poc.

Sheet 1: test_steps  → step by step per TC (Action, Object_Path, Value)
Sheet 2: objects     → locator definitions (auto-create .rs)
Sheet 3: summary     → deskripsi per TC (untuk dokumentasi & Ollama context)

Taruh di: Data Files/
Jalankan: python3 create_excel_template.py
"""
import pandas as pd
import os

# ── Sheet 1: test_steps ───────────────────────────────────────────────────────
# Kolom:
#   TC_ID       → identifier unik TC
#   TC_Name     → nama TC (jadi nama class Keyword)
#   Step_No     → nomor urut step (untuk readability)
#   Action      → openBrowser | maximizeWindow | setText | click |
#                 verifyElementPresent | verifyElementText | closeBrowser
#   Object_Path → path di Object Repository (kosongkan jika tidak ada object)
#   Value       → nilai input, bisa GlobalVariable.Xxx atau string biasa
#   Expected    → expected result (untuk dokumentasi)
#   Notes       → catatan tambahan (opsional, tidak dipakai generate)
steps_data = [
    # ── TC001: Login Valid ────────────────────────────────────────────────────
    {'TC_ID':'TC001','TC_Name':'Login_Valid',    'Step_No':1,'Action':'openBrowser',         'Object_Path':'',                        'Value':'',                       'Expected':'Browser terbuka',               'Notes':''},
    {'TC_ID':'TC001','TC_Name':'Login_Valid',    'Step_No':2,'Action':'maximizeWindow',      'Object_Path':'',                        'Value':'',                       'Expected':'Window maximize',               'Notes':''},
    {'TC_ID':'TC001','TC_Name':'Login_Valid',    'Step_No':3,'Action':'setText',             'Object_Path':'Login/Textfield_Login',   'Value':'GlobalVariable.Username', 'Expected':'Email terisi',                  'Notes':'Pakai GlobalVariable'},
    {'TC_ID':'TC001','TC_Name':'Login_Valid',    'Step_No':4,'Action':'setText',             'Object_Path':'Login/Textfield_Password','Value':'GlobalVariable.Password', 'Expected':'Password terisi',               'Notes':'Pakai GlobalVariable'},
    {'TC_ID':'TC001','TC_Name':'Login_Valid',    'Step_No':5,'Action':'click',               'Object_Path':'Login/btn_submit',        'Value':'',                       'Expected':'Form submitted',                'Notes':''},
    {'TC_ID':'TC001','TC_Name':'Login_Valid',    'Step_No':6,'Action':'closeBrowser',        'Object_Path':'',                        'Value':'',                       'Expected':'Browser tertutup',              'Notes':''},

    # ── TC002: Login Invalid ──────────────────────────────────────────────────
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':1,'Action':'openBrowser',         'Object_Path':'',                        'Value':'',                       'Expected':'Browser terbuka',               'Notes':''},
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':2,'Action':'maximizeWindow',      'Object_Path':'',                        'Value':'',                       'Expected':'Window maximize',               'Notes':''},
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':3,'Action':'setText',             'Object_Path':'Login/Textfield_Login',   'Value':'wrong@email.com',         'Expected':'Email terisi',                  'Notes':'Pakai email salah'},
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':4,'Action':'setText',             'Object_Path':'Login/Textfield_Password','Value':'wrongpassword',           'Expected':'Password terisi',               'Notes':'Pakai password salah'},
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':5,'Action':'click',               'Object_Path':'Login/btn_submit',        'Value':'',                       'Expected':'Form submitted',                'Notes':''},
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':6,'Action':'verifyElementPresent','Object_Path':'Login/Textfield_Login',   'Value':'',                       'Expected':'Halaman login masih tampil',    'Notes':'Pastikan tidak redirect'},
    {'TC_ID':'TC002','TC_Name':'Login_Invalid',  'Step_No':7,'Action':'closeBrowser',        'Object_Path':'',                        'Value':'',                       'Expected':'Browser tertutup',              'Notes':''},

    # ── TC003: Login Empty Fields ─────────────────────────────────────────────
    {'TC_ID':'TC003','TC_Name':'Login_Empty',    'Step_No':1,'Action':'openBrowser',         'Object_Path':'',                        'Value':'',                       'Expected':'Browser terbuka',               'Notes':''},
    {'TC_ID':'TC003','TC_Name':'Login_Empty',    'Step_No':2,'Action':'maximizeWindow',      'Object_Path':'',                        'Value':'',                       'Expected':'Window maximize',               'Notes':''},
    {'TC_ID':'TC003','TC_Name':'Login_Empty',    'Step_No':3,'Action':'click',               'Object_Path':'Login/btn_submit',        'Value':'',                       'Expected':'Form submitted kosong',         'Notes':'Tidak isi apapun'},
    {'TC_ID':'TC003','TC_Name':'Login_Empty',    'Step_No':4,'Action':'verifyElementPresent','Object_Path':'Login/Textfield_Login',   'Value':'',                       'Expected':'Validation message muncul',     'Notes':''},
    {'TC_ID':'TC003','TC_Name':'Login_Empty',    'Step_No':5,'Action':'closeBrowser',        'Object_Path':'',                        'Value':'',                       'Expected':'Browser tertutup',              'Notes':''},
]

# ── Sheet 2: objects ──────────────────────────────────────────────────────────
# Kolom:
#   Object_Path    → path di Object Repository (folder/namaObject)
#   Selector_Type  → BASIC atau XPATH
#   Selector_Value → nilai selector
#   Description    → keterangan element (untuk dokumentasi & AI context)
objects_data = [
    {
        'Object_Path':    'Login/Textfield_Login',
        'Selector_Type':  'XPATH',
        'Selector_Value': "//*[@id = 'email']",
        'Description':    'Email input field on Login page'
    },
    {
        'Object_Path':    'Login/Textfield_Password',
        'Selector_Type':  'XPATH',
        'Selector_Value': "//*[@id = 'password']",
        'Description':    'Password input field on Login page'
    },
    {
        'Object_Path':    'Login/btn_submit',
        'Selector_Type':  'XPATH',
        'Selector_Value': '//*[@id="root"]/div/div/div/div[2]/form/button',
        'Description':    'Submit / Login button on Login page'
    },
]

# ── Sheet 3: summary ──────────────────────────────────────────────────────────
# Kolom:
#   TC_ID       → sama dengan test_steps
#   TC_Name     → nama TC
#   Description → deskripsi bebas (dipakai Ollama untuk enrichment)
#   Priority    → High / Medium / Low
#   Status      → Draft / Ready / Done
summary_data = [
    {
        'TC_ID':       'TC001',
        'TC_Name':     'Login_Valid',
        'Description': 'Verifikasi user bisa login dengan credential yang valid dan berhasil masuk ke aplikasi',
        'Priority':    'High',
        'Status':      'Ready'
    },
    {
        'TC_ID':       'TC002',
        'TC_Name':     'Login_Invalid',
        'Description': 'Verifikasi system menolak login dengan credential yang salah dan tetap di halaman login',
        'Priority':    'High',
        'Status':      'Ready'
    },
    {
        'TC_ID':       'TC003',
        'TC_Name':     'Login_Empty',
        'Description': 'Verifikasi system menampilkan validasi jika form disubmit tanpa diisi',
        'Priority':    'Medium',
        'Status':      'Ready'
    },
]

# ── Write Excel ───────────────────────────────────────────────────────────────
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_cases.xlsx')

with pd.ExcelWriter(out, engine='openpyxl') as writer:
    pd.DataFrame(steps_data).to_excel(writer,   sheet_name='test_steps', index=False)
    pd.DataFrame(objects_data).to_excel(writer, sheet_name='objects',    index=False)
    pd.DataFrame(summary_data).to_excel(writer, sheet_name='summary',    index=False)

    # Auto-width kolom supaya readable
    from openpyxl.utils import get_column_letter
    for sheet_name in ['test_steps', 'objects', 'summary']:
        ws = writer.sheets[sheet_name]
        for col in ws.columns:
            max_len = max((len(str(cell.value or '')) for cell in col), default=0)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 60)

print(f"✅ Created: {out}")
print(f"\nSheet 'test_steps' : {len(steps_data)} rows  ({pd.DataFrame(steps_data)['TC_ID'].nunique()} TCs)")
print(f"Sheet 'objects'    : {len(objects_data)} objects")
print(f"Sheet 'summary'    : {len(summary_data)} TC descriptions")
print(f"\nBuka di Excel/Numbers untuk edit.")