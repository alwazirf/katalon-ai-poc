#!/usr/bin/env python3
"""
========================================
 Katalon Script Generator via Ollama
 katalon-ai-poc — Recommended Approach
========================================
Flow:
  Excel test_steps  → Python convert → Groovy (deterministik, 100% akurat)
  Excel objects     → auto-create .rs files di Object Repository
  Excel summary     → Ollama enrich assertions (opsional, bonus)

Usage:
  python3 generate.py
  python3 generate.py --model llama3.2:3b
  python3 generate.py --excel "Data Files/test_cases.xlsx"
"""

import pandas as pd
import requests
import os, sys, argparse, time, uuid
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

# ─── CONFIG ───────────────────────────────────────────────────────────────────
PROJECT_ROOT  = os.path.dirname(os.path.abspath(__file__))
KEYWORDS_DIR  = os.path.join(PROJECT_ROOT, 'Keywords', 'keywords')
TC_DIR        = os.path.join(PROJECT_ROOT, 'Test Cases', 'Generated')
OBJ_REPO_DIR  = os.path.join(PROJECT_ROOT, 'Object Repository')
EXCEL_DEFAULT = os.path.join(PROJECT_ROOT, 'Data Files', 'test_cases.xlsx')
OLLAMA_URL    = 'http://localhost:11434/api/generate'
DEFAULT_MODEL = 'llama3.1:8b'
# ──────────────────────────────────────────────────────────────────────────────

def print_banner():
    print("""
╔══════════════════════════════════════════════╗
║   Katalon Script Generator  🤖               ║
║   katalon-ai-poc  ×  Ollama (local LLM)      ║
╚══════════════════════════════════════════════╝
""")

# ─── STEP 1: Object Repository ────────────────────────────────────────────────

def generate_rs_xml(object_path, selector_type, selector_value, description=''):
    name = object_path.split('/')[-1]
    root = Element('WebElementEntity')
    SubElement(root, 'description').text   = description
    SubElement(root, 'name').text          = name
    SubElement(root, 'tag').text           = ''
    SubElement(root, 'elementGuidId').text = str(uuid.uuid4())

    col = SubElement(root, 'selectorCollection')

    # Selalu pakai XPATH — Katalon ignore BASIC saat runtime
    # Kalau input BASIC (misal //*[@id='email']), tetap masuk sebagai XPATH
    e_xpath = SubElement(col, 'entry')
    SubElement(e_xpath, 'key').text   = 'XPATH'
    SubElement(e_xpath, 'value').text = selector_value

    SubElement(root, 'selectorMethod').text       = 'XPATH'
    SubElement(root, 'smartLocatorEnabled').text  = 'false'
    SubElement(root, 'useRalativeImagePath').text = 'false'

    raw    = tostring(root, encoding='unicode')
    pretty = minidom.parseString(raw).toprettyxml(indent='   ')
    lines  = [l for l in pretty.split('\n') if l.strip()]
    lines[0] = '<?xml version="1.0" encoding="UTF-8"?>'
    return '\n'.join(lines)

def create_object_repository(df_objects):
    print("📦 Creating Object Repository (.rs files)...")
    created, skipped = 0, 0

    for _, row in df_objects.iterrows():
        obj_path  = str(row['Object_Path']).strip()
        sel_type  = str(row['Selector_Type']).strip()
        sel_value = str(row['Selector_Value']).strip()
        desc      = str(row.get('Description', '')).strip()
        if desc == 'nan': desc = ''

        parts     = obj_path.split('/')
        dir_path  = os.path.join(OBJ_REPO_DIR, *parts[:-1])
        full_path = os.path.join(dir_path, parts[-1] + '.rs')

        if os.path.exists(full_path):
            print(f"   ⏭  Skip → {obj_path}")
            skipped += 1
            continue

        os.makedirs(dir_path, exist_ok=True)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(generate_rs_xml(obj_path, sel_type, sel_value, desc))
        print(f"   ✅ {obj_path}.rs")
        created += 1

    print(f"   📊 {created} created, {skipped} skipped\n")

# ─── STEP 2: Keyword dari test_steps (deterministik) ─────────────────────────

def format_value(val):
    val = str(val).strip()
    if val in ['', 'nan']:         return '""'
    if val.startswith('GlobalVariable.'): return val
    return f'"{val}"'

def build_keyword_groovy(tc_name, steps):
    class_name  = tc_name.replace(' ', '').replace('_', '')
    method_defs = []
    method_names = []

    for _, row in steps.sort_values('Step_No').iterrows():
        action    = str(row['Action']).strip()
        obj       = str(row['Object_Path']).strip() if str(row['Object_Path']) not in ['nan',''] else ''
        val       = str(row['Value']).strip()       if str(row['Value'])       not in ['nan',''] else ''
        obj_short = obj.split('/')[-1] if obj else ''
        step_no   = int(row['Step_No'])

        if action == 'openBrowser':
            m_name = 'openBrowser'
            m_body = 'WebUI.openBrowser(GlobalVariable.Url)'
        elif action == 'maximizeWindow':
            m_name = 'maximizeWindow'
            m_body = 'WebUI.maximizeWindow()'
        elif action == 'closeBrowser':
            m_name = 'closeBrowser'
            m_body = 'WebUI.closeBrowser()'
        elif action == 'setText' and obj:
            m_name = f'step{step_no}_setText_{obj_short}'
            m_body = f"WebUI.setText(findTestObject('{obj}'), {format_value(val)})"
        elif action == 'click' and obj:
            m_name = f'step{step_no}_click_{obj_short}'
            m_body = f"WebUI.click(findTestObject('{obj}'))"
        elif action == 'verifyElementPresent' and obj:
            m_name = f'step{step_no}_verify_{obj_short}'
            m_body = f"WebUI.verifyElementPresent(findTestObject('{obj}'), 5)"
        elif action == 'verifyElementText' and obj:
            m_name = f'step{step_no}_verifyText_{obj_short}'
            m_body = f"WebUI.verifyElementText(findTestObject('{obj}'), {format_value(val)})"
        else:
            m_name = f'step{step_no}_{action}'
            m_body = f"// TODO: {action} → '{obj}' value='{val}'"

        method_names.append(m_name)
        method_defs.append(f"""
    @Keyword
    def {m_name}() {{
        {m_body}
    }}""")

    do_all = '\n        '.join([f'{m}()' for m in method_names])

    return f"""package keywords

import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import com.kms.katalon.core.annotation.Keyword
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import internal.GlobalVariable as GlobalVariable

public class {class_name}Keywords {{
{"".join(method_defs)}

    @Keyword
    def doAll() {{
        {do_all}
    }}
}}
"""

# ─── STEP 3: Test Case wrapper ────────────────────────────────────────────────

def build_tc_groovy(tc_id, tc_name):
    class_name = tc_name.replace(' ', '').replace('_', '')
    return f"""import static com.kms.katalon.core.checkpoint.CheckpointFactory.findCheckpoint
import static com.kms.katalon.core.testcase.TestCaseFactory.findTestCase
import static com.kms.katalon.core.testdata.TestDataFactory.findTestData
import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import internal.GlobalVariable as GlobalVariable

// {tc_id} - {tc_name}
CustomKeywords.'keywords.{class_name}Keywords.doAll'()
"""

def build_tc_metadata(tc_id, tc_name, description=''):
    """Generate .tc XML metadata file dengan testSteps agar muncul di Manual view."""
    class_name  = tc_name.replace(' ', '').replace('_', '')
    keyword_fqn = f'keywords.{class_name}Keywords.doAll'
    guid        = str(uuid.uuid4())
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<TestCaseEntity>
   <description>{description}</description>
   <name>{tc_id}_{class_name}</name>
   <tag></tag>
   <comment></comment>
   <testCaseGuid>{guid}</testCaseGuid>
   <testSteps>
      <testStep>
         <description>{keyword_fqn}</description>
         <index>0</index>
         <keyword>callCustomKeyword</keyword>
         <customKeywordName>{keyword_fqn}</customKeywordName>
         <enabled>true</enabled>
         <objectClass>com.kms.katalon.core.testcase.TestStep</objectClass>
      </testStep>
   </testSteps>
</TestCaseEntity>
"""

# ─── STEP 4: Ollama enrich assertions dari summary ────────────────────────────

def ask_ollama(prompt, model):
    try:
        resp = requests.post(OLLAMA_URL, json={
            "model": model, "prompt": prompt, "stream": False
        }, timeout=180)
        resp.raise_for_status()
        return resp.json().get('response', '')
    except requests.exceptions.ConnectionError:
        return None
    except requests.exceptions.Timeout:
        return None

def get_enrichment(tc_name, description, steps_groovy, model):
    prompt = f"""You are a Katalon Studio QA expert.

Test case: {tc_name}
Description: {description}

Current test steps (Groovy):
{steps_groovy}

Based on the description, suggest 2-3 additional WebUI assertion lines in Groovy
that would make this test more robust. Use only these methods:
- WebUI.verifyElementPresent(findTestObject('...'), 5)
- WebUI.verifyElementText(findTestObject('...'), 'expected text')
- WebUI.verifyElementVisible(findTestObject('...'))
- WebUI.verifyUrl('...')

Return ONLY the Groovy assertion lines. No explanation. No method wrapper."""
    return ask_ollama(prompt, model)

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def save_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"   💾 {os.path.relpath(path, PROJECT_ROOT)}")

def generate_all(excel_path, model):
    print_banner()

    print(f"📖 Reading: {os.path.relpath(excel_path, PROJECT_ROOT)}")
    if not os.path.exists(excel_path):
        print(f"❌ Not found: {excel_path}")
        print(f"   Buat dulu: cd 'Data Files' && python3 create_excel_template.py")
        sys.exit(1)

    xl = pd.ExcelFile(excel_path)
    sheets = xl.sheet_names
    print(f"   Sheets: {sheets}\n")

    # ── Object Repository
    if 'objects' in sheets:
        create_object_repository(xl.parse('objects'))
    else:
        print("⚠️  Sheet 'objects' tidak ditemukan, skip .rs generation\n")

    # ── Summary untuk Ollama context
    summary_map = {}
    if 'summary' in sheets:
        for _, row in xl.parse('summary').iterrows():
            summary_map[str(row['TC_ID']).strip()] = str(row['Description']).strip()

    # ── Generate dari test_steps
    df_steps = xl.parse('test_steps')
    grouped  = df_steps.groupby('TC_ID')
    total    = len(grouped)
    print(f"🧪 Found {total} TC(s): {list(grouped.groups.keys())}\n")

    results = []
    for idx, (tc_id, steps) in enumerate(grouped, 1):
        tc_name    = steps.iloc[0]['TC_Name']
        class_name = tc_name.replace(' ', '').replace('_', '')
        desc       = summary_map.get(tc_id, '')

        print(f"[{idx}/{total}] 🔄 {tc_id}: {tc_name}")
        if desc:
            print(f"   📝 {desc[:80]}{'...' if len(desc)>80 else ''}")

        # Keyword (deterministik dari Excel)
        print(f"   ⚙️  Converting steps → Keyword...")
        kw_code = build_keyword_groovy(tc_name, steps)
        kw_path = os.path.join(KEYWORDS_DIR, f"{class_name}Keywords.groovy")
        save_file(kw_path, kw_code)

        # Test Case — butuh 2 file: .groovy (script) + .tc (metadata Katalon)
        tc_code = build_tc_groovy(tc_id, tc_name)
        tc_path = os.path.join(TC_DIR, f"{tc_id}_{class_name}.groovy")
        save_file(tc_path, tc_code)

        tc_meta      = build_tc_metadata(tc_id, tc_name, desc)
        tc_meta_path = os.path.join(TC_DIR, f"{tc_id}_{class_name}.tc")
        save_file(tc_meta_path, tc_meta)

        # Ollama enrich (jika ada description di summary)
        if desc:
            print(f"   🤖 Ollama enriching assertions ({model})...")
            t0 = time.time()
            suggestions = get_enrichment(tc_name, desc, kw_code, model)
            elapsed = time.time() - t0
            if suggestions:
                print(f"   ⏱  {elapsed:.1f}s — 💡 Suggested assertions:")
                for line in suggestions.strip().split('\n'):
                    if line.strip() and not line.strip().startswith('//'):
                        print(f"      + {line.strip()}")
            else:
                print(f"   ⚠️  Ollama tidak merespons, skip enrichment")
        else:
            print(f"   ℹ️  Tidak ada description di sheet summary, skip Ollama")

        results.append((tc_id, tc_name))
        print()

    print("═" * 52)
    print(f"🎉 Done! {len(results)} TC(s) generated\n")
    for tc_id, tc_name in results:
        print(f"   ✅ {tc_id} - {tc_name}")
    print()
    print("👉 Buka Katalon → klik kanan project → Refresh")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--excel', default=EXCEL_DEFAULT)
    parser.add_argument('--model', default=DEFAULT_MODEL)
    args = parser.parse_args()
    generate_all(args.excel, args.model)