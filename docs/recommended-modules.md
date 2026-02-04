# 推奨Pythonモジュール

アプリに特定の機能を追加する際に推奨するPythonモジュールです。

## PDF作成

### ReportLab (`reportlab`)
- Pythonで直接PDFを生成
- インストール:
  - Linux/macOS: `venv/bin/pip install reportlab`
  - Windows (Git Bash): `venv/Scripts/pip.exe install reportlab`
- 用途: 請求書、レポート、証明書の発行
- **日本語対応**: BIZ UDGothicフォント（TTF形式）を使用
- **重要**: ReportLabはTTF形式のフォントが必要です（OTF形式は非対応）

**フォントのセットアップ（生成AI向け指示）**:

日本語PDFを出力するには、BIZ UDGothicフォント（TTF形式）が必要です。
生成AIは、PDF出力機能の実装時に以下の手順でフォントをセットアップしてください。

1. **GitHubからzipアーカイブをダウンロード**
   - `scripts/download.py`を使用（クロスプラットフォーム対応）
   ```bash
   # Linux/macOS
   venv/bin/python scripts/download.py "https://github.com/googlefonts/morisawa-biz-ud-gothic/releases/download/v1.051/BIZUDGothic.zip"

   # Windows (Git Bash)
   venv/Scripts/python.exe scripts/download.py "https://github.com/googlefonts/morisawa-biz-ud-gothic/releases/download/v1.051/BIZUDGothic.zip"
   ```

2. **zipファイルを展開**
   - `scripts/unzip.py`を使用して展開
   ```bash
   # Linux/macOS
   venv/bin/python scripts/unzip.py BIZUDGothic.zip ./temp_fonts

   # Windows (Git Bash)
   venv/Scripts/python.exe scripts/unzip.py BIZUDGothic.zip ./temp_fonts
   ```

3. **必要なフォントファイルを配置**
   ```bash
   # 配置先ディレクトリを作成
   mkdir -p project/assets/fonts/

   # TTFファイルをコピー
   cp temp_fonts/BIZUDGothic-Regular.ttf project/assets/fonts/
   cp temp_fonts/BIZUDGothic-Bold.ttf project/assets/fonts/
   ```

4. **一時ファイルを削除**
   ```bash
   rm -rf temp_fonts BIZUDGothic.zip
   ```

**使用例**:
```python
from django.http import HttpResponse
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
from pathlib import Path


def generate_pdf(request):
    # フォント登録（TTF形式）
    font_dir = Path(settings.BASE_DIR) / 'assets' / 'fonts'
    pdfmetrics.registerFont(TTFont('BIZUDGothic', str(font_dir / 'BIZUDGothic-Regular.ttf')))
    pdfmetrics.registerFont(TTFont('BIZUDGothic-Bold', str(font_dir / 'BIZUDGothic-Bold.ttf')))

    # PDFをメモリ上に作成
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # 日本語テキストを描画
    p.setFont('BIZUDGothic-Bold', 24)
    p.drawString(50, height - 50, '請求書')

    p.setFont('BIZUDGothic', 12)
    p.drawString(50, height - 100, '株式会社サンプル 御中')
    p.drawString(50, height - 130, 'ご請求金額: ¥100,000')

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="invoice.pdf"'
    return response
```

**表形式のPDF作成例**:
```python
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.http import HttpResponse
from django.conf import settings
from io import BytesIO
from pathlib import Path


def generate_table_pdf(request):
    # フォント登録（TTF形式）
    font_dir = Path(settings.BASE_DIR) / 'assets' / 'fonts'
    pdfmetrics.registerFont(TTFont('BIZUDGothic', str(font_dir / 'BIZUDGothic-Regular.ttf')))

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    # テーブルデータ
    data = [
        ['商品名', '数量', '単価', '金額'],
        ['サービスA', '1', '¥50,000', '¥50,000'],
        ['サービスB', '2', '¥25,000', '¥50,000'],
        ['', '', '合計', '¥100,000'],
    ]

    table = Table(data, colWidths=[200, 60, 80, 80])
    table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'BIZUDGothic', 10),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    doc.build([table])

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="table.pdf"'
    return response
```

## Excelファイル作成

### openpyxl (`openpyxl`)
- .xlsx形式の読み書き、セルのスタイリング対応
- インストール:
  - Linux/macOS: `venv/bin/pip install openpyxl`
  - Windows (Git Bash): `venv/Scripts/pip.exe install openpyxl`
- 用途: データエクスポート、帳票出力
- **注意**: django-import-export用に既にインストール済み

**使用例**:
```python
from openpyxl import Workbook
from django.http import HttpResponse

def export_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "データ一覧"

    # ヘッダー
    ws.append(['ID', '名前', '日付'])

    # データ
    for item in MyModel.objects.all():
        ws.append([item.id, item.name, item.created_at])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="data.xlsx"'
    wb.save(response)
    return response
```

## QRコード生成

### qrcode (`qrcode`)
- QRコードをSVG形式で生成（デフォルト）
- インストール:
  - Linux/macOS: `venv/bin/pip install qrcode`
  - Windows (Git Bash): `venv/Scripts/pip.exe install qrcode`
- 用途: チケット発行、URL短縮
- **PNG等の画像形式が必要な場合**:
  - Linux/macOS: `venv/bin/pip install qrcode[pil]`
  - Windows (Git Bash): `venv/Scripts/pip.exe install qrcode[pil]`

**使用例**:
```python
import qrcode
from io import BytesIO
from django.http import HttpResponse

def generate_qr(request):
    # QRコード生成
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data('https://example.com')
    qr.make(fit=True)

    # PNG画像として出力
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    return HttpResponse(buffer, content_type='image/png')
```

## 画像処理

### Pillow (`Pillow`)
- 画像のリサイズ、回転、フィルタ適用
- インストール:
  - Linux/macOS: `venv/bin/pip install Pillow`
  - Windows (Git Bash): `venv/Scripts/pip.exe install Pillow`
- 用途: サムネイル生成、画像アップロード処理

**使用例**:
```python
from PIL import Image
from django.core.files.uploadedfile import InMemoryUploadedFile
from io import BytesIO

def resize_image(uploaded_file, max_width=800):
    img = Image.open(uploaded_file)

    # アスペクト比を保ったままリサイズ
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.LANCZOS)

    # BytesIOに保存
    buffer = BytesIO()
    img.save(buffer, format=img.format)
    buffer.seek(0)

    return InMemoryUploadedFile(
        buffer, None, uploaded_file.name,
        uploaded_file.content_type, buffer.tell(), None
    )
```

## HTTP通信

### httpx (`httpx`)
- 同期・非同期両対応のモダンなHTTPクライアント
- インストール:
  - Linux/macOS: `venv/bin/pip install httpx`
  - Windows (Git Bash): `venv/Scripts/pip.exe install httpx`
- 用途: 外部API連携、Webスクレイピング、Webhook送信
- **特徴**: requestsライクなAPI、async/await対応、HTTP/2サポート

**使用例（同期）**:
```python
import httpx

def fetch_api_data():
    response = httpx.get('https://api.example.com/data')
    response.raise_for_status()
    return response.json()

def post_webhook(url, payload):
    response = httpx.post(url, json=payload, timeout=30.0)
    response.raise_for_status()
    return response.json()
```

**使用例（非同期）**:
```python
import httpx

async def fetch_multiple_apis(urls):
    async with httpx.AsyncClient() as client:
        responses = []
        for url in urls:
            response = await client.get(url)
            responses.append(response.json())
        return responses
```

**タイムアウト設定**:
```python
import httpx

# タイムアウトを細かく設定
timeout = httpx.Timeout(10.0, connect=5.0)
client = httpx.Client(timeout=timeout)

response = client.get('https://api.example.com/data')
```
