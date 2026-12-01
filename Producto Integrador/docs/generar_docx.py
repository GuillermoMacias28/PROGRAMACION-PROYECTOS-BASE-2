"""
generar_docx.py — Genera docs/entregable_final.docx

Misma información que entregable_final.pdf, en formato Word. Toma el contenido
de generar_pdf.py, lo convierte con pandoc y ajusta estilos, portada, índice y
numeración de páginas (la portada y el índice no llevan número).

Requiere:  pandoc, LibreOffice (para calcular los números del índice)
Uso:       python docs/generar_docx.py
"""

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

DOCS = os.path.dirname(os.path.abspath(__file__))
TMPD = tempfile.mkdtemp()
ENLACE_PENDIENTE = "[Pendiente: agregar enlace del repositorio de GitHub]"

fuente_pdf = open(os.path.join(DOCS, "generar_pdf.py"), encoding="utf-8").read()
g = {"__file__": os.path.join(DOCS, "generar_pdf.py"), "__name__": "contenido"}
exec(compile(fuente_pdf[:fuente_pdf.index('\nCSS = """')], "generar_pdf.py", "exec"), g)
CONTENIDO, TOC, EQUIPO = g["CONTENIDO"], g["TOC"], g["EQUIPO"]
PROFESOR, PERIODO, FECHA, CARPETA = g["PROFESOR"], g["PERIODO"], g["FECHA"], g["CARPETA"]

MONO = "Courier New"
bloques = []


def guardar_codigo(m):
    clase, pre, pie = m.group(1), m.group(2), m.group(3)
    bloques.append(("codigo", clase, html.unescape(pre), pie))
    return f"<p>@@BLOQUE{len(bloques) - 1}@@</p>"


def guardar_imagen(m):
    src, ancho, pie = m.group(1), m.group(2), m.group(3)
    bloques.append(("imagen", "", "", pie))
    return (f'<p><img src="{src.replace("file://", "")}" width="{ancho}%" alt=""></p>'
            f"<p>@@BLOQUE{len(bloques) - 1}@@</p>")


cuerpo = re.sub(r'<figure class="codigo ?([^"]*)"><pre>(.*?)</pre>(?:<figcaption>(.*?)</figcaption>)?</figure>',
                guardar_codigo, CONTENIDO, flags=re.S)
cuerpo = re.sub(r'<figure class="imagen"><img src="([^"]+)" style="width:(\d+)%">\s*'
                r'<figcaption>(.*?)</figcaption></figure>', guardar_imagen, cuerpo, flags=re.S)
cuerpo = cuerpo.replace("<p>@@PORTADA@@</p>", "")
cuerpo = "<p>@@PORTADA@@</p>" + cuerpo

ruta_html = os.path.join(TMPD, "contenido.html")
with open(ruta_html, "w", encoding="utf-8") as f:
    f.write(f"<html><head><meta charset='utf-8'></head><body>{cuerpo}</body></html>")
ruta_base = os.path.join(TMPD, "base.docx")
subprocess.run(["pandoc", ruta_html, "-f", "html", "-t", "docx", "-o", ruta_base], check=True, cwd=DOCS)

z = zipfile.ZipFile(ruta_base)
partes = {n: z.read(n) for n in z.namelist()}
doc = partes["word/document.xml"].decode("utf-8")
estilos = partes["word/styles.xml"].decode("utf-8")


def x(t):
    return html.escape(t, quote=False)


def run(texto, tam=None, negrita=False, cursiva=False, color=None, fuente=None, resaltar=False):
    p = ""
    if fuente:
        p += f'<w:rFonts w:ascii="{fuente}" w:hAnsi="{fuente}" w:cs="{fuente}"/>'
    if negrita:
        p += "<w:b/>"
    if cursiva:
        p += "<w:i/>"
    if color:
        p += f'<w:color w:val="{color}"/>'
    if tam:
        p += f'<w:sz w:val="{int(tam * 2)}"/><w:szCs w:val="{int(tam * 2)}"/>'
    if resaltar:
        p += '<w:highlight w:val="yellow"/>'
    return f'<w:r><w:rPr>{p}</w:rPr><w:t xml:space="preserve">{x(texto)}</w:t></w:r>'


def par(runs, jc=None, antes=0, despues=0, extra=""):
    p = f'<w:spacing w:before="{antes}" w:after="{despues}"/>'
    if jc:
        p += f'<w:jc w:val="{jc}"/>'
    return f'<w:p><w:pPr>{extra}{p}</w:pPr>{runs}</w:p>'


def pie_figura(texto):
    return par(run(re.sub("<[^>]+>", "", html.unescape(texto)), tam=9.5, cursiva=True), "center", 60, 200,
               '<w:keepLines/>')


ANCHO_TEXTO = 9406
BORDE = '<w:pBdr>' + "".join(f'<w:{l} w:val="single" w:sz="6" w:space="4" w:color="999999"/>'
                             for l in ("top", "left", "bottom", "right")) + '</w:pBdr>'


def bloque_codigo(clase, texto, pie):
    tam = 6.5 if "tabla" in clase else 7 if "chico" in clase else 8
    lineas = texto.strip("\n").split("\n")
    sangria = 0
    if "tabla" in clase:
        ancho = int(max(len(l) for l in lineas) * tam * 0.6 * 20) + 300
        sangria = max(0, (ANCHO_TEXTO - ancho) // 2)
    lin_exacta = int(tam * 1.25 * 20)
    xml = []
    for i, linea in enumerate(lineas):
        n = len(lineas)
        mantener = '<w:keepNext/>' if n <= 15 or i < 2 or (i >= n - 3 and (pie or i < n - 1)) else ""
        xml.append(f'<w:p><w:pPr><w:pStyle w:val="Codigo"/>{mantener}<w:keepLines/>{BORDE}'
                   f'<w:spacing w:before="0" w:after="0" w:line="{lin_exacta}" w:lineRule="exact"/>'
                   f'<w:ind w:left="{sangria + 100}" w:right="{sangria + 100}"/><w:jc w:val="left"/></w:pPr>'
                   f'{run(linea, tam=tam, fuente=MONO)}</w:p>')
    if pie:
        xml.append(pie_figura(pie))
    else:
        xml.append(par("", despues=120))
    return "".join(xml)


for i, (tipo, clase, texto, pie) in enumerate(bloques):
    patron = re.compile(r'<w:p>(?:(?!<w:p>).)*?@@BLOQUE%d@@.*?</w:p>' % i, re.S)
    nuevo = bloque_codigo(clase, texto, pie) if tipo == "codigo" else pie_figura(pie)
    doc = patron.sub(lambda m: nuevo, doc, count=1)

doc = re.sub(r'(<w:p>)(<w:pPr>(?:(?!</w:pPr>).)*</w:pPr>)?(<w:r>(?:(?!</w:r>).)*<w:drawing>)',
             lambda m: m.group(1) + '<w:pPr><w:keepNext/><w:jc w:val="center"/>'
             '<w:spacing w:before="120" w:after="0"/></w:pPr>' + m.group(3), doc, flags=re.S)

def mantener_con_codigo(texto):
    pars = list(re.finditer(r'<w:p>(?:(?!<w:p>).)*?</w:p>', texto, re.S))
    salida, ultimo = [], 0
    for a, b in zip(pars, pars[1:]):
        if a.end() == b.start() and 'w:val="Codigo"' in b.group(0)[:80] and 'w:val="Codigo"' not in a.group(0):
            t = a.group(0)
            t = t.replace("<w:pPr>", "<w:pPr><w:keepNext/>", 1) if "<w:pPr>" in t else \
                t.replace("<w:p>", "<w:p><w:pPr><w:keepNext/></w:pPr>", 1)
            salida.append(texto[ultimo:a.start()] + t)
            ultimo = a.end()
    return "".join(salida) + texto[ultimo:]


doc = mantener_con_codigo(doc)

TBL_PR = ('<w:tblPr><w:tblStyle w:val="Table"/><w:tblW w:w="5000" w:type="pct"/><w:jc w:val="center"/>'
          '<w:tblBorders>' + "".join(f'<w:{l} w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                                     for l in ("top", "left", "bottom", "right", "insideH", "insideV"))
          + '</w:tblBorders><w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>'
          '</w:tblCellMar><w:tblLook w:val="0020" w:firstRow="1"/></w:tblPr>')
doc = re.sub(r'<w:tblPr>.*?</w:tblPr>', TBL_PR, doc, flags=re.S)


def ajustar_tabla(m):
    t = m.group(0)
    t = t.replace("<w:trPr>", "<w:trPr><w:cantSplit/>")
    t = re.sub(r'<w:tr>(?!<w:trPr>)', '<w:tr><w:trPr><w:cantSplit/></w:trPr>', t)
    filas = t.split("</w:tr>")
    filas[0] = re.sub(r'<w:tcPr>', '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/>', filas[0])
    filas[0] = filas[0].replace("<w:trPr>", "<w:trPr><w:tblHeader/>", 1)
    t = "</w:tr>".join(filas)
    t = re.sub(r'(<w:p>)(<w:pPr>)?', lambda mm: '<w:p><w:pPr><w:spacing w:before="20" w:after="20"/>'
               '<w:jc w:val="left"/>' + ("" if mm.group(2) else "</w:pPr>"), t)
    t = re.sub(r'(<w:r>)(<w:rPr>)?', lambda mm: '<w:r><w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/>'
               + ("" if mm.group(2) else "</w:rPr>"), t)
    return t


doc = re.sub(r'<w:tbl>.*?</w:tbl>', ajustar_tabla, doc, flags=re.S)
doc = re.sub(r'(</w:tbl>)', r'\1' + par("", despues=60), doc)

# ---------- portada e índice ----------
C_OSC, C_MED = "3A3838", "757171"
portada = [
    par(run("Universidad Autónoma de Tamaulipas", 17, True, color=C_OSC), "center", 500),
    par(run("Facultad de Ingeniería Tampico", 12, color=C_OSC), "center"),
    par(run("Ingeniería en Sistemas Computacionales", 12, color=C_OSC), "center"),
    par(run("SQLexer: Transpilador de SQL a Python", 22, True, color=C_OSC), "center", 1500, 200,
        '<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="12" w:color="AEAAAA"/></w:pBdr>'
        '<w:ind w:left="300" w:right="300"/>'),
    par(run("Proyecto Integrador", 13, color=C_OSC), "center", 120),
    par(run("Programación de Sistemas de Base 2", 13, color=C_OSC), "center"),
    par(run(f"Semestre {PERIODO}", 13, color=C_OSC), "center"),
    par(run("Profesor", 12, True, color=C_OSC), "center", 1300),
    par(run(PROFESOR, 12, color=C_OSC), "center"),
    par(run("Integrantes", 12, True, color=C_OSC), "center", 240),
]
for nombre, matricula in EQUIPO:
    portada.append(par(run(nombre, 12, color=C_OSC) + '<w:r><w:tab/></w:r>' + run(matricula, 12, color=C_MED),
                       None, 0, 0, '<w:tabs><w:tab w:val="left" w:pos="6100"/></w:tabs><w:ind w:left="2100"/>'))
portada += [
    par(run("Repositorio", 12, True, color=C_OSC), "center", 240),
    par(run(ENLACE_PENDIENTE, 11, color=C_OSC, resaltar=True), "center"),
    par(run(f"Carpeta: {CARPETA}", 10.5, color=C_OSC), "center"),
    par(run(f"Tampico, Tamaulipas, a {FECHA}", 12, color=C_OSC), "center", 2400),
    None,
    par(run("Índice", 15, True), None, 0, 240),
]


def indice(paginas):
    xml = ['<w:p><w:pPr><w:pStyle w:val="TOC1"/><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9350"/>'
           '</w:tabs></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
           '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
           '<w:r><w:fldChar w:fldCharType="separate"/></w:r></w:p>']
    for nivel, ident, titulo in TOC:
        texto = html.unescape(titulo).replace("\xa0\xa0", ". ") if nivel == 1 else html.unescape(titulo).strip()
        texto_toc = texto
        b = nivel == 1
        xml.append(f'<w:p><w:pPr><w:pStyle w:val="TOC{nivel}"/><w:tabs><w:tab w:val="right" w:leader="dot" '
                   f'w:pos="9350"/></w:tabs><w:spacing w:before="{120 if b else 40}" w:after="0"/>'
                   f'<w:ind w:left="{0 if b else 440}"/></w:pPr>'
                   f'<w:hyperlink w:anchor="{ident}" w:history="1">{run(texto_toc, 11.5, b)}'
                   f'<w:r><w:rPr>{"<w:b/>" if b else ""}</w:rPr><w:tab/></w:r>'
                   f'{run(str(paginas.get(ident, "")), 11.5, b)}</w:hyperlink></w:p>')
    xml.append('<w:p><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')
    return "".join(xml)


MARGENES = ('<w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1417" w:right="1417" w:bottom="1417" '
            'w:left="1417" w:header="708" w:footer="708" w:gutter="0"/>')
SECT_INDICE = '<w:p><w:pPr><w:sectPr>' + MARGENES + '</w:sectPr></w:pPr></w:p>'
SECT_PORTADA = ('<w:p><w:pPr><w:sectPr>' + MARGENES + '<w:pgBorders w:offsetFrom="text">'
         + "".join(f'<w:{l} w:val="single" w:sz="12" w:space="24" w:color="757171"/>'
                   for l in ("top", "left", "bottom", "right"))
         + '</w:pgBorders></w:sectPr></w:pPr></w:p>')
SECT2 = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdPie"/><w:pgSz w:w="12240" w:h="15840"/>'
         '<w:pgMar w:top="1417" w:right="1417" w:bottom="1417" w:left="1417" w:header="708" w:footer="708" '
         'w:gutter="0"/><w:pgNumType w:start="1"/></w:sectPr>')
doc = re.sub(r'<w:sectPr\s*/>|<w:sectPr\b.*?</w:sectPr>', lambda m: SECT2, doc, flags=re.S)
if 'xmlns:r=' not in doc[:2000]:
    doc = doc.replace("<w:document ", '<w:document xmlns:r="http://schemas.openxmlformats.org/officeDocument/'
                      '2006/relationships" ', 1)
patron_portada = re.compile(r'<w:p>(?:(?!<w:p>).)*?@@PORTADA@@.*?</w:p>', re.S)

ESTILOS = {
    "Normal": '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
              '<w:pPr><w:spacing w:after="140" w:line="264" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr>'
              '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/>'
              '<w:sz w:val="23"/><w:szCs w:val="23"/><w:lang w:val="es-MX"/></w:rPr></w:style>',
    "BodyText": '<w:style w:type="paragraph" w:styleId="BodyText"><w:name w:val="Body Text"/>'
                '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="0" w:after="140"/>'
                '<w:jc w:val="both"/></w:pPr></w:style>',
    "FirstParagraph": '<w:style w:type="paragraph" w:styleId="FirstParagraph"><w:name w:val="First Paragraph"/>'
                      '<w:basedOn w:val="BodyText"/><w:next w:val="BodyText"/><w:qFormat/></w:style>',
    "Compact": '<w:style w:type="paragraph" w:styleId="Compact"><w:name w:val="Compact"/>'
               '<w:basedOn w:val="BodyText"/><w:qFormat/><w:pPr><w:spacing w:before="0" w:after="60"/>'
               '</w:pPr></w:style>',
    "Heading1": '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
                '<w:basedOn w:val="Normal"/><w:next w:val="BodyText"/><w:uiPriority w:val="9"/><w:qFormat/>'
                '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="400" w:after="160"/><w:jc w:val="left"/>'
                '<w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:bCs/><w:color w:val="000000"/>'
                '<w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>',
    "Heading2": '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>'
                '<w:basedOn w:val="Normal"/><w:next w:val="BodyText"/><w:uiPriority w:val="9"/><w:qFormat/>'
                '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="100"/><w:jc w:val="left"/>'
                '<w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:bCs/><w:color w:val="000000"/>'
                '<w:sz w:val="25"/><w:szCs w:val="25"/></w:rPr></w:style>',
    "VerbatimChar": '<w:style w:type="character" w:customStyle="1" w:styleId="VerbatimChar">'
                    '<w:name w:val="Verbatim Char"/><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"'
                    ' w:cs="Courier New"/><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr></w:style>',
    "Hyperlink": '<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/>'
                 '<w:rPr><w:color w:val="000000"/></w:rPr></w:style>',
}
for sid, defin in ESTILOS.items():
    patron = re.compile(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % sid, re.S)
    if patron.search(estilos):
        estilos = patron.sub(lambda m: defin, estilos, count=1)
    else:
        estilos = estilos.replace("</w:styles>", defin + "</w:styles>")
for sid, nombre in (("Codigo", "Código"), ("TOC1", "toc 1"), ("TOC2", "toc 2")):
    if f'w:styleId="{sid}"' not in estilos:
        estilos = estilos.replace("</w:styles>", f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name '
                                  f'w:val="{nombre}"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="left"/>'
                                  f'</w:pPr></w:style></w:styles>')
estilos = re.sub(r'<w:rPrDefault>.*?</w:rPrDefault>',
                 '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" '
                 'w:cs="Calibri"/><w:sz w:val="23"/><w:szCs w:val="23"/><w:lang w:val="es-MX"/></w:rPr>'
                 '</w:rPrDefault>', estilos, flags=re.S)

PIE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
       '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
       '<w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:sz w:val="20"/></w:rPr>'
       '<w:fldChar w:fldCharType="begin"/></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr>'
       '<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr>'
       '<w:fldChar w:fldCharType="separate"/></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:t>1</w:t></w:r>'
       '<w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
rels = partes["word/_rels/document.xml.rels"].decode("utf-8").replace(
    "</Relationships>", '<Relationship Id="rIdPie" Type="http://schemas.openxmlformats.org/officeDocument/'
    '2006/relationships/footer" Target="footer1.xml"/></Relationships>')
tipos = partes["[Content_Types].xml"].decode("utf-8").replace(
    "</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-'
    'officedocument.wordprocessingml.footer+xml"/></Types>')


ORDEN = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs "
           "suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi "
           "adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection "
           "textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid "
           "vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl "
           "cs em lang eastAsianLayout specVanish oMath",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
}


def ordenar_hijos(texto_xml):
    from lxml import etree
    raiz = etree.fromstring(texto_xml.encode("utf-8"))
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for nombre, orden in ORDEN.items():
        pos = {n: i for i, n in enumerate(orden.split())}
        for nodo in raiz.iter(ns + nombre):
            vistos, hijos = set(), []
            for h in list(nodo):
                local = etree.QName(h).localname
                nodo.remove(h)
                if local in vistos:
                    continue
                vistos.add(local)
                hijos.append(h)
            hijos.sort(key=lambda h: pos.get(etree.QName(h).localname, 999))
            nodo.extend(hijos)
    return etree.tostring(raiz, xml_declaration=True, encoding="UTF-8", standalone=True).decode("utf-8")


def escribir(destino, paginas):
    pre = "".join(SECT_PORTADA if b is None else b for b in portada)
    final = ordenar_hijos(patron_portada.sub(lambda m: pre + indice(paginas) + SECT_INDICE, doc, count=1))
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zout:
        for nombre, datos in partes.items():
            if nombre.endswith("/"):
                continue
            if nombre == "word/document.xml":
                datos = final.encode("utf-8")
            elif nombre == "word/styles.xml":
                datos = ordenar_hijos(estilos).encode("utf-8")
            elif nombre == "word/_rels/document.xml.rels":
                datos = rels.encode("utf-8")
            elif nombre == "[Content_Types].xml":
                datos = tipos.encode("utf-8")
            zout.writestr(nombre, datos)
        zout.writestr("word/footer1.xml", PIE)


def paginas_reales(ruta_docx):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", TMPD, ruta_docx],
                   check=True, capture_output=True)
    ruta_pdf = os.path.join(TMPD, os.path.splitext(os.path.basename(ruta_docx))[0] + ".pdf")
    texto = subprocess.run(["pdftotext", "-layout", ruta_pdf, "-"], capture_output=True, text=True).stdout
    hojas = texto.split("\f")
    resultado = {}
    for nivel, ident, titulo in TOC:
        t = html.unescape(titulo).replace("\xa0\xa0", ". ") if nivel == 1 else html.unescape(titulo).strip()
        for n, hoja in enumerate(hojas[2:], 1):
            if any(l.strip() == t for l in hoja.splitlines()):
                resultado[ident] = n
                break
    return resultado, len(hojas) - 1


borrador = os.path.join(TMPD, "borrador.docx")
escribir(borrador, {})
paginas, total = paginas_reales(borrador)
destino = os.path.join(DOCS, "entregable_final.docx")
escribir(destino, paginas)
faltan = [i for _, i, _ in TOC if i not in paginas]
print(f"DOCX generado: {destino}")
print(f"  páginas aprox.: {total}; secciones sin número localizado: {faltan or 'ninguna'}")
