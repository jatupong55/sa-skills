# คู่มือ SA Document Tools

SA Document Tools เป็นปลั๊กอินต้นแบบสำหรับ **Claude Code** ช่วย SA วิเคราะห์ ร่าง และแก้ไขเอกสารซอฟต์แวร์ มี 3 สกิลให้เลือกตามงาน คู่มือนี้อธิบายวิธีติดตั้ง ตั้งค่าไฟล์ ClaudeDocs และเรียกใช้แต่ละสกิล

> **อ่านก่อนตั้งค่าไฟล์ลับ:** เมื่อสกิลอ่าน ClaudeDocs แล้ว เนื้อหาจะถูกใส่ใน context ของ Claude Code และส่งไปยัง model provider ที่กำหนดไว้ รวมถึงอาจอยู่ใน session transcript หากนโยบายของคุณห้ามส่งข้อมูลออกจากเครื่อง อย่าตั้งค่าเปิดให้อ่านไฟล์นี้

## เริ่มใช้งาน

### สิ่งที่ต้องมี

- ติดตั้ง Claude Code แล้ว
- Python 3.9 ขึ้นไป (ใช้ตอนสกิลอ่าน ClaudeDocs; ไม่ต้องใช้เพื่อติดตั้งปลั๊กอิน)
- ไฟล์ ClaudeDocs ที่ต้องการให้สกิลใช้เป็นแนวทาง
- Provider และบัญชีที่ได้รับอนุญาตให้ประมวลผลข้อมูลในไฟล์นั้น

### ติดตั้งปลั๊กอินด้วยคำสั่งเดียว

ใน Claude Code ให้พิมพ์:

```text
/plugin install jatupong55/sa-skills
```

ปลั๊กอินจะติดตั้งให้บัญชีผู้ใช้บนเครื่องนี้และใช้ได้ในทุกโปรเจกต์ Claude Code วิธีนี้ไม่ต้อง clone repo หรือกำหนด `--plugin-dir` ต้องใช้ Claude Code รุ่น 2.1.337 ขึ้นไป

### ตั้งค่า ClaudeDocs ก่อนใช้ครั้งแรกบนเครื่อง

ClaudeDocs อยู่คนละตำแหน่งได้ในแต่ละเครื่อง จึงต้องตั้งค่าพาธและ opt-in แยกกันบนแต่ละเครื่อง ตั้งค่าจาก terminal แล้วเปิด Claude Code **ก่อนเรียกใช้สกิล**:

**Windows PowerShell**

```powershell
$env:SA_CLAUDE_DOCS_PATH = 'C:\path\on\this\machine\ClaudeDocs.md'
$env:SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT = '1'
py -3 --version
claude
```

**macOS, Linux หรือ Bash**

```bash
export SA_CLAUDE_DOCS_PATH='/path/on/this/machine/ClaudeDocs.md'
export SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1
python3 --version
claude
```

หากติดตั้งปลั๊กอินไปแล้ว ให้เปิด Claude Code ใหม่จาก terminal นี้เพื่อให้สกิลเห็นค่าที่ตั้งไว้ ไม่ต้องติดตั้งปลั๊กอินซ้ำ

เปลี่ยนค่าพาธตัวอย่างให้ตรงกับตำแหน่งไฟล์บนเครื่องของคุณ ตำแหน่งอาจต่างกันในแต่ละเครื่อง พาธและไฟล์จริงเป็นข้อมูลลับ จึงไม่ควรใส่ไว้ใน repo หรือส่งให้ผู้อื่น

ค่าตัวแปรข้างต้นมีผลกับ terminal session ที่ตั้งค่าไว้ หากเปิด terminal ใหม่ ให้ตั้งค่าอีกครั้ง

## ตั้งค่า ClaudeDocs

ตัวแปรที่ใช้มี 2 ค่า:

| ตัวแปร | ใช้ทำอะไร |
| --- | --- |
| `SA_CLAUDE_DOCS_PATH` | พาธแบบ absolute ไปยังไฟล์ ClaudeDocs หนึ่งไฟล์บนเครื่องนั้น |
| `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` | ยืนยันให้ helper อ่านไฟล์และนำเนื้อหาเข้า context ของ Claude Code |

ก่อนเริ่มงาน สกิลทุกตัวจะเรียกตัวช่วยเพื่ออ่าน ClaudeDocs ตามพาธที่ตั้งไว้ ตำแหน่งไฟล์แต่ละเครื่องไม่จำเป็นต้องเหมือนกัน ให้ตั้ง `SA_CLAUDE_DOCS_PATH` แยกบนแต่ละเครื่อง ตัวช่วยจะหยุดโดยไม่อ่านไฟล์ หากขาดพาธหรือไม่ได้ตั้ง opt-in อย่างชัดเจน

ไฟล์ที่รองรับคือ Markdown หรือข้อความ UTF-8 ขนาดไม่เกิน 1 MiB จะใช้ไฟล์ไม่มีนามสกุลก็ได้ แต่ต้องระบุไฟล์เดียว ห้ามระบุโฟลเดอร์ ตัวช่วยปฏิเสธ symbolic link/reparse point, UNC path และ remote Windows drive ด้วย ส่วนบน POSIX ไม่สามารถตรวจจับ network mount ได้ทุกรูปแบบ จึงควรใช้ไฟล์ใน local drive

ตัวช่วยอ่านไฟล์โดยไม่เรียก network API และไม่เขียนเนื้อหาต้นฉบับลงดิสก์ แต่เมื่อ Claude Code ใช้เนื้อหานั้นแล้ว จะถือว่าเนื้อหาถูกส่งเข้า model context และอาจถูกบันทึกใน session ตามการตั้งค่าของ provider โปรดอ่าน [นโยบายการใช้ข้อมูลของ Claude Code](https://code.claude.com/docs/en/data-usage) ก่อนเปิดใช้

## เรียกใช้สกิลแบบถามตอบ

พิมพ์ชื่อสกิลแล้วกด Enter ได้เลย ไม่ต้องเตรียมพาธหรือกรอกข้อมูลให้ครบก่อน สกิลจะตรวจสิ่งที่มีในบทสนทนาและ workspace แล้วถามเฉพาะข้อมูลที่ยังขาด คุณตอบเป็นข้อความ แนบเอกสาร หรือส่งพาธไฟล์ที่ Claude Code เข้าถึงได้

```text
/sa-doc-analyzer
/sa-doc-drafter
/sa-doc-editor
```

ถ้าชื่อสั้นชนกับสกิลอื่น ให้ใช้ชื่อเต็มที่ขึ้นต้นด้วย `/sa-document-tools:` แทน

| สกิล | เมื่อเรียกโดยไม่มีข้อมูล จะถามหา |
| --- | --- |
| `/sa-doc-analyzer` | เอกสารที่ต้องการวิเคราะห์ และหัวข้อที่อยากให้เน้นถ้ามี |
| `/sa-doc-drafter` | ประเภทเอกสารกับ brief หรือเป้าหมายของเอกสาร รวมถึงข้อมูลที่ขาดและมีผลต่อเนื้อหา |
| `/sa-doc-editor` | เอกสารเป้าหมายกับสิ่งที่ต้องการแก้ และผลลัพธ์ที่คาดหวังถ้ายังไม่ชัด |

สกิลจะถามด้วยภาษาที่คุณใช้ และรอคำตอบก่อนเริ่มงานที่ต้องใช้ข้อมูลนั้น หากข้อมูลมีครบอยู่แล้ว ไม่ถามซ้ำ

### วิเคราะห์เอกสาร

เรียก `/sa-doc-analyzer` แล้วแนบเอกสารหรือส่งพาธไฟล์ที่ต้องการวิเคราะห์ หากมีประเด็นที่อยากให้เน้นก็บอกเพิ่มได้ สกิลอ่านเอกสารและรายงานข้อเท็จจริง ช่องว่าง ความขัดแย้ง สมมติฐาน และคำถาม โดยไม่แก้ไขไฟล์ต้นฉบับ

### ร่างเอกสาร

เรียก `/sa-doc-drafter` แล้วบอกเป้าหมายหรือแนบ brief สกิลจะเลือกประเภทเอกสารให้เมื่อชัดเจน หรือถามให้เลือกจาก `requirements`, `api-spec`, `adr` และ `test-plan` หากยังแยกไม่ได้ สามารถส่งเอกสารอ้างอิงและพาธปลายทางเพิ่มเติมได้ หากไม่กำหนดปลายทาง สกิลจะใช้ `docs/drafts/<topic>.md` และไม่เขียนทับไฟล์ที่มีอยู่

### แก้ไขเอกสาร

เรียก `/sa-doc-editor` แล้วแนบไฟล์หรือส่งพาธเอกสาร พร้อมบอกสิ่งที่ต้องการเปลี่ยน หากไม่ต้องการแก้ต้นฉบับ ให้ส่งสำเนาของเอกสารแทน สกิลจะรักษาส่วนที่ไม่เกี่ยวข้องและสรุปการแก้ไขให้

## ทดลองจากตัวอย่างใน repo

ตัวอย่างทั้งหมดเป็นข้อมูลสมมติ ไม่มีเนื้อหาจาก ClaudeDocs

### ทดลองวิเคราะห์

```text
/sa-doc-analyzer examples/outputs/workshop-booking-requirements.md
```

ดูตัวอย่างรูปแบบผลลัพธ์ที่ [ตัวอย่างผลวิเคราะห์](examples/outputs/workshop-booking-analysis.md)

### ทดลองร่าง

```text
/sa-doc-drafter requirements Draft from examples/briefs/workshop-booking-brief.md docs/drafts/workshop-booking-draft.md
```

อ่าน brief ได้ที่ [ตัวอย่าง brief](examples/briefs/workshop-booking-brief.md) และดูเอกสารตัวอย่างที่ [ตัวอย่าง Requirements](examples/outputs/workshop-booking-requirements.md)

### ทดลองแก้ไข

ก่อนเริ่ม ให้ทำสำเนา `examples/outputs/workshop-booking-requirements.md` ไปที่ `docs/drafts/workshop-booking-to-edit.md` จากนั้นเรียกสกิล:

```text
/sa-doc-editor docs/drafts/workshop-booking-to-edit.md Apply the change request in examples/edits/workshop-booking-change-request.md
```

คำขอตัวอย่างคือ [change request](examples/edits/workshop-booking-change-request.md) ส่วน [ตัวอย่างสรุปการแก้ไข](examples/outputs/workshop-booking-edit-summary.md) แสดงรูปแบบการรายงานผล

## ประเภทเอกสารและข้อจำกัด

Template ที่มีให้ใน `templates/`:

- `requirements.md` — เอกสารข้อกำหนด
- `api-spec.md` — ข้อกำหนด API
- `adr.md` — บันทึกการตัดสินใจด้านสถาปัตยกรรม
- `test-plan.md` — แผนการทดสอบ

Prototype นี้รับเอกสาร Markdown และข้อความ UTF-8 เป็นหลัก และสร้างผลลัพธ์เป็น Markdown ยังไม่รองรับการแปลงหรือแก้ไข DOCX, PDF, spreadsheet หรือ slide deck โดยตรง

ตัวตรวจใน `scripts/validate_sa_markdown.py` ตรวจเฉพาะหัวข้อที่จำเป็นตาม template ไม่ได้ตรวจข้อเท็จจริง คุณภาพของข้อกำหนด หรือความถูกต้องเชิงความหมาย

## แก้ปัญหาเบื้องต้น

- **สกิลแจ้งว่าอ่าน ClaudeDocs ไม่ได้:** ตรวจว่าตั้งตัวแปรทั้งสองใน terminal เดียวกับที่ใช้เปิด Claude Code และ `SA_CLAUDE_DOCS_PATH` ชี้ไปยังไฟล์ข้อความที่อ่านได้ ไม่ใช่โฟลเดอร์
- **เรียกสกิลไม่พบ:** ตรวจว่า plugin แสดงใน `/plugin` หรือไม่ จากนั้นลอง `/reload-plugins` และเรียกชื่อที่ขึ้นต้นด้วย `/sa-document-tools:` อีกครั้ง
- **ตัวตรวจหัวข้อแจ้งว่าขาดหัวข้อ:** เพิ่มหัวข้อที่แจ้งในเอกสาร แล้วเรียกตรวจอีกครั้ง การตรวจนี้ยืนยันเฉพาะโครงสร้าง Markdown
