import csv
from datetime import datetime
from xml.sax.saxutils import escape

HEADERS = ['Test', 'Beklenen', 'Ölçülen', 'Süre (ms)', 'Durum', 'Kaynak']


def rows(results):
    return [[r.name, r.expected, r.measured, f'{r.duration_ms:.3f}', 'Başarılı' if r.passed else 'Başarısız', 'Gerçek donanım' if r.source == 'hardware' else 'Simülasyon'] for r in results]


def export_csv(path, results, session_id):
    with open(path, 'w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerow(['Oturum'] + HEADERS)
        for row in rows(results):
            writer.writerow([session_id] + row)


def export_pdf(path, results, session_id):
    from PySide6.QtGui import QTextDocument, QPageSize
    from PySide6.QtPrintSupport import QPrinter
    total = len(results)
    passed = sum(r.passed for r in results)
    mean = sum(r.duration_ms for r in results) / total if total else 0
    def cell(value, tag='td'):
        bg = '#e2e8f0' if tag == 'th' else '#ffffff'
        color = '#166534' if value == 'Başarılı' else '#b91c1c' if value == 'Başarısız' else '#172033'
        return f'<{tag} style="padding:5px;border:1px solid #cbd5e1;background-color:{bg};color:{color}">{escape(str(value))}</{tag}>'
    body = '<tr>' + ''.join(cell(h, 'th') for h in HEADERS) + '</tr>'
    body += ''.join('<tr>' + ''.join(cell(v) for v in row) + '</tr>' for row in rows(results))
    html = f'''<html><body style="font-family:Arial;font-size:10pt;color:#172033">
    <h1 style="color:#0369a1">AutoTest Studio</h1><h2>Donanım Test Raporu</h2>
    <p>Rapor tarihi: {datetime.now():%d.%m.%Y %H:%M}</p>
    <p>Oturum: {escape(str(session_id))}</p>
    <table width="100%" cellpadding="8" bgcolor="#e2e8f0"><tr><td>Toplam<br/><b>{total}</b></td><td>Başarılı<br/><b style="color:#166534">{passed}</b></td><td>Başarısız<br/><b style="color:#b91c1c">{total-passed}</b></td><td>Ortalama süre<br/><b>{mean:.3f} ms</b></td></tr></table>
    <p>{"Simülasyon sonuçları fiziksel donanım ölçümü değildir." if any(r.source != "hardware" for r in results) else "Gerçek donanım test sonuçları."}</p>
    <table cellspacing="0" width="100%"><thead>{body.split("</tr>", 1)[0]}</tr></thead><tbody>{body.split("</tr>", 1)[1]}</tbody></table></body></html>'''
    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(str(path))
    printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    document = QTextDocument()
    document.setHtml(html)
    document.print_(printer)
    if printer.printerState() == QPrinter.PrinterState.Error:
        raise OSError('PDF oluşturulamadı.')
