#!/usr/bin/env python3
"""Genera las páginas en español (carpeta es/) a partir de las páginas en inglés.

Uso:
    python3 scripts/paginas_es.py            # escribe es/*.html
    python3 scripts/paginas_es.py --check    # solo avisa si es/ no está al día

No edites es/*.html a mano: cambia la página en inglés (data-en, data-es y el
texto interior) o los textos de este archivo, y vuelve a ejecutar el script.
Se detiene si encuentra un texto que no tiene traducción.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "es"
SITE = "https://ysbusinessservices.com"
NAME = "YS Business Services LLC"

# página en inglés: (página en español, título, descripción)
PAGES = {
    "index.html": ("index.html", "Ayuda en español para tiendas latinas de NC y SC | YS",
        "Tiendas mexicanas y latinas de Carolina del Norte y del Sur: lista de EBT gratis y revisión gratis de su perfil de Google. En español y por WhatsApp."),
    "contractors.html": ("contratistas.html", "Google Business Profile para contratistas en Charlotte, NC",
        f"{NAME} ayuda a contratistas de Charlotte, NC a recibir más llamadas con optimización de Google Business Profile, reseñas y CRM. Auditoría gratis y atención en español."),
    "services.html": ("servicios.html", "Servicios para contratistas y negocios en Charlotte, NC",
        "Google Business Profile, reseñas, CRM, páginas web, contabilidad básica y apoyo para crear tu empresa. Para contratistas y pequeños negocios de Charlotte, NC, en español."),
    "audit.html": ("auditoria-gratis.html", "Auditoría gratis de tu perfil de Google • YS Business Services",
        "Pide una auditoría gratis de tu Google Business Profile. Descubre por qué tu negocio puede estar perdiendo llamadas desde Google Maps y recibe los resultados por correo."),
    "contact.html": ("contacto.html", f"Contacto y cotización • {NAME}",
        f"Solicita una cotización a {NAME}. Cuéntanos sobre tu negocio y el servicio que necesitas, y te contactaremos con precio y próximos pasos."),
    "about.html": ("nosotros.html", f"Nosotros • {NAME}",
        f"Conoce a {NAME} y cómo ayudamos a contratistas y pequeños negocios de Carolina del Norte a organizarse, mejorar su presencia en línea y crecer."),
    "testimonials.html": ("nuestra-historia.html", f"Nuestra historia • {NAME}",
        f"Conoce al fundador de {NAME}, un servicio de apoyo para negocios con base en Charlotte, NC, que atiende en español a contratistas y pequeños negocios."),
    "faqs.html": ("preguntas.html", "Preguntas frecuentes sobre Google Business Profile | YS Business Services",
        "Respuestas sobre la optimización de Google Business Profile, contabilidad básica, creación de empresas, pagos y qué necesitas para empezar."),
    "nationwide.html": ("todo-el-pais.html", "Google Business Profile a distancia en todo EE. UU. • YS Business Services",
        "Optimización de Google Business Profile, reseñas, CRM y apoyo para pequeños negocios en todo Estados Unidos. Servicio 100% remoto y en español."),
    "content-studio.html": ("content-studio.html", "Redes sociales para pequeños negocios • YS Content Studio",
        "Campañas para Facebook e Instagram en español e inglés, con imágenes de tu marca y publicaciones programadas. Nada sale sin tu aprobación. Para pequeños negocios."),
    "resources.html": ("recursos.html", f"Recursos para pequeños negocios • {NAME}",
        "Recursos gratis, guías prácticas y artículos para contratistas y pequeños negocios que quieren mejor presencia en línea, más clientes y sistemas más claros."),
    "resource-gbp-guide.html": ("guia-google-business-profile.html", "Guía de Google Business Profile para contratistas • YS Business Services",
        "Guía práctica para contratistas: cómo mejorar tu perfil de Google, verte más profesional en línea y recibir más llamadas y solicitudes de cotización."),
    "resource-checklist.html": ("checklist.html", "Checklist gratis para tu negocio • YS Business Services",
        "Checklist gratis para que contratistas y pequeños negocios se vean más profesionales en internet y mejoren su visibilidad, la confianza y la llegada de clientes."),
    "article-more-calls-google.html": ("mas-llamadas-google.html", "5 razones por las que tu negocio no recibe más llamadas desde Google",
        "Las razones más comunes por las que un negocio local no recibe más llamadas desde Google, y qué mejorar para ganar visibilidad, confianza y clientes."),
    "thanks.html": ("gracias.html", f"Gracias • {NAME}",
        f"Gracias por escribir a {NAME}. Te contactaremos pronto."),
    "thanks-audit.html": ("gracias-auditoria.html", f"Gracias • {NAME}",
        f"Gracias por pedir la auditoría gratis de tu Google Business Profile a {NAME}. Esto es lo que sigue."),
    "thanks-guide.html": ("gracias-guia.html", f"Gracias • {NAME}",
        f"Gracias por tu compra. Aquí está el siguiente paso para recibir la guía de {NAME}."),
}

# alt y aria-label de imágenes y enlaces
ATTRS = {
    "YS Business Services LLC logo": "Logo de YS Business Services LLC",
    "Business support and systems illustration": "Ilustración de apoyo y sistemas para negocios",
    "Google Business Profile calls and leads illustration": "Ilustración de llamadas y clientes desde Google Business Profile",
    "Google Business Profile audit illustration": "Ilustración de la auditoría de Google Business Profile",
    "Business growth and online presence illustration": "Ilustración de crecimiento y presencia en línea de un negocio",
    "Calls icon": "Ícono de llamadas",
    "Contractors representation": "Ilustración de contratistas",
    "Google Business Profile guide for contractors": "Guía de Google Business Profile para contratistas",
    "Organization icon": "Ícono de organización",
    "Trust icon": "Ícono de confianza",
    "Remote business growth and online presence illustration": "Ilustración de crecimiento y presencia en línea a distancia",
    "Business resources and checklist illustration": "Ilustración de recursos y checklist para negocios",
    "Business resources illustration": "Ilustración de recursos para negocios",
    "Business Data Screens Illustration": "Ilustración de pantallas con datos de un negocio",
    "Audit request confirmation illustration": "Ilustración de confirmación de la auditoría",
    "Guide purchase and download illustration": "Ilustración de la compra y descarga de la guía",
    "Social media links": "Enlaces a redes sociales",
    "Drawing of a Latino grocery store": "Dibujo de una tienda latina",
    "EBT checklist in Spanish": "Lista de EBT en español",
    "Drawing of a phone showing a store": "Dibujo de un teléfono que muestra una tienda",
    "Drawing of a review with stars": "Dibujo de una reseña con estrellas",
    "Drawing of a crate with groceries": "Dibujo de una caja con alimentos",
}

# textos sin data-es; los que valen igual en los dos idiomas van con su mismo texto
LOOSE = {
    "United States": "Estados Unidos",
    f"Thank You • {NAME}": f"Gracias • {NAME}",
    "Don’t fill this out:": "No llenes este campo:",
    **{t: t for t in (NAME, "Charlotte, NC", "Starter", "Growth", "Pro Systems", "YS Content Studio", "EN", "ES", "©", "•")},
}

# datos para buscadores (JSON-LD)
JSONLD = {
    "YS Business Services LLC helps Latino grocery stores in North Carolina and South Carolina get ready for the SNAP stocking deadline and get found on Google. It also supports contractors and small businesses. Remote service in Spanish and English.":
        "YS Business Services LLC ayuda a tiendas latinas de Carolina del Norte y Carolina del Sur a prepararse para la fecha de inventario de SNAP y a que las encuentren en Google. También atiende a contratistas y pequeños negocios. Servicio a distancia, en español e inglés.",
    "How much does it cost?": "¿Cuánto cuesta?",
    "The checklist and the first review are free. If you want us to do the work afterwards, the price depends on what your store needs. You get it in writing before we start.":
        "La lista y la primera revisión son gratis. Si después quiere que hagamos el trabajo, el precio depende de lo que necesite su tienda. Se lo damos por escrito antes de empezar.",
    "Do you come to my store?": "¿Vienen a mi tienda?",
    "No. We help stores in North Carolina and South Carolina remotely, by phone, WhatsApp and video call.":
        "No. Atendemos a distancia a tiendas de Carolina del Norte y Carolina del Sur, por teléfono, WhatsApp y videollamada.",
    "Can you get my store approved for EBT?": "¿Ustedes sacan el permiso de EBT?",
    "No. Only the USDA gives that approval. We explain the requirements to you in Spanish.":
        "No. Ese permiso lo da el USDA. Nosotros le explicamos los requisitos en español.",
    "Does the checklist apply to my butcher shop?": "¿La lista también aplica a mi carnicería?",
    "It depends. Specialty stores, such as some butcher shops, can qualify through their sales instead of their inventory. Check with the USDA which way your store was approved.":
        "Depende. Las tiendas especializadas, como algunas carnicerías, pueden calificar por sus ventas y no por su inventario. Confirme con el USDA por cuál vía aprobaron la suya.",
    "Do I have to sign anything for the Google review?": "¿Tengo que firmar algo para la revisión de Google?",
    "No. We only need the name of your store and the city.":
        "No. Solo necesitamos el nombre de su tienda y la ciudad.",
    f"{NAME} helps contractors and small businesses in North Carolina with Google Business Profile optimization, review management, CRM setup, business formation support, and bookkeeping/QuickBooks support.":
        f"{NAME} ayuda a contratistas y pequeños negocios de Carolina del Norte con optimización de Google Business Profile, manejo de reseñas, configuración de CRM, apoyo en formación de empresas y contabilidad básica/QuickBooks.",
    "Do you provide legal or tax advice?": "¿Ofrecen asesoría legal o fiscal?",
    f"No. {NAME} is not a law firm or CPA firm. We provide administrative and business support services only.":
        f"No. {NAME} no es una firma de abogados ni de CPA. Solo ofrecemos apoyo administrativo y empresarial.",
    "How fast can you deliver?": "¿Qué tan rápido entregan?",
    "Most setups begin quickly after onboarding. Timelines depend on the service requested and the access/information provided by the client.":
        "La mayoría inicia rápido después del onboarding. El tiempo depende del servicio y de los accesos e información que entregue el cliente.",
    "What should I start with?": "¿Con qué debería empezar?",
    "If you want more calls, start with Google Business Profile optimization and a reviews system. If you are losing leads, add CRM setup and follow-up workflow support.":
        "Si quieres más llamadas, empieza con la optimización de Google Business Profile y un sistema de reseñas. Si pierdes leads, agrega CRM y seguimiento.",
    "Do you work only with contractors?": "¿Trabajan solo con contratistas?",
    "No. We support contractors and many types of small businesses, including salons, cleaning services, landscaping, auto repair, restaurants, retail, and more.":
        "No. Apoyamos a contratistas y a muchos tipos de pequeños negocios: salones, limpieza, landscaping, talleres de autos, restaurantes, tiendas y más.",
    "Do you offer support in Spanish and English?": "¿Ofrecen atención en español e inglés?",
    "Yes. We provide support in both English and Spanish.": "Sí. Atendemos en inglés y en español.",
    "How do I request a quote?": "¿Cómo pido una cotización?",
    "You can request a quote through the website contact form or call/text 980-382-1014.":
        "Puedes pedirla en el formulario de contacto de la página o llamar o enviar un texto al 980-382-1014.",
    "Google Business Profile Optimization & Small Business Support": "Optimización de Google Business Profile y apoyo para pequeños negocios",
    "Remote Google Business Profile optimization, review systems, CRM setup, and small business support delivered by video call and screen share to businesses anywhere in the United States.":
        "Optimización de Google Business Profile, sistemas de reseñas, configuración de CRM y apoyo para pequeños negocios, a distancia, por videollamada y pantalla compartida, en todo Estados Unidos.",
    "Social Media Content & Scheduling": "Contenido y programación de redes sociales",
    "Social media campaigns for small businesses: posts in English and Spanish, images with your logo, scheduling on Facebook and Instagram, and daily texts for Facebook groups.":
        "Campañas de redes sociales para pequeños negocios: publicaciones en español e inglés, imágenes con tu logo, programación en Facebook e Instagram y textos diarios para grupos de Facebook.",
}
JSONLD_TEXT_KEYS = {"description", "serviceType", "text"}


def es_url(source):
    page = PAGES[source][0]
    return f"{SITE}/es/" if page == "index.html" else f"{SITE}/es/{page.removesuffix('.html')}"


def one(pattern, new, text, what, flags=re.S):
    """Reemplaza exactamente una aparición; si no hay una sola, se detiene."""
    text, n = re.subn(pattern, lambda m: new(m) if callable(new) else new, text, flags=flags)
    if n != 1:
        raise SystemExit(f"{what}: esperaba 1 aparición y hay {n}")
    return text


class Loose(HTMLParser):
    """Encuentra textos y atributos visibles que se quedarían en inglés."""

    def __init__(self):
        super().__init__()
        self.skip, self.found = 0, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.skip += tag in ("script", "style")
        for key in ("alt", "aria-label"):
            if attrs.get(key) and attrs[key] not in ATTRS and attrs[key] not in ("Instagram", "Facebook"):
                self.found.append(f'{key}="{attrs[key]}"')

    def handle_endtag(self, tag):
        self.skip -= tag in ("script", "style")

    def handle_data(self, data):
        data = " ".join(data.split())
        if not self.skip and data and data not in LOOSE:
            self.found.append(data)


def translate_json(node, key=None):
    if isinstance(node, dict):
        return {k: translate_json(v, k) for k, v in node.items()}
    if isinstance(node, list):
        return [translate_json(v, key) for v in node]
    if node in JSONLD:
        return JSONLD[node]
    if key in JSONLD_TEXT_KEYS or (isinstance(node, str) and node.endswith("?")):
        raise SystemExit(f"JSON-LD sin traducción: {node}")
    return node


def build(source):
    page, title, description = PAGES[source]
    text = (ROOT / source).read_text(encoding="utf-8")

    # 1) textos con data-es
    tagged = re.compile(r'<(\w+)((?:\s+[\w:-]+(?:="[^"]*")?)*\s*)>([^<]*)</\1>')
    blank = []

    def swap(match):
        tag, attrs, _ = match.groups()
        spanish = re.search(r'\sdata-es="([^"]*)"', attrs)
        if not spanish:
            return match[0]
        attrs = re.sub(r'\s+data-(?:en|es)="[^"]*"', "", attrs).rstrip()
        blank.append(match[0])
        # marca para distinguir lo ya traducido de lo suelto
        return f"<{tag}{attrs}>\x01{html.escape(html.unescape(spanish[1]), quote=False)}\x02</{tag}>"

    text = tagged.sub(swap, text)
    if "data-en=" in text or "data-es=" in text:
        raise SystemExit(f"{source}: hay un elemento con data-en/data-es que no se pudo traducir")

    # 2) lo suelto: revisar que todo tenga traducción y aplicarla
    body_at = text.index("<body")
    head, body = text[:body_at], text[body_at:]
    check = Loose()
    check.feed(re.sub("\x01.*?\x02", "", body, flags=re.S))
    if check.found:
        raise SystemExit(f"{source}: sin traducción al español: {check.found}")
    for english, spanish in LOOSE.items():
        if english != spanish:
            body = re.sub(rf"(>\s*){re.escape(english)}", rf"\g<1>{spanish}", body)
    body = re.sub(r'\b(alt|aria-label)="([^"]*)"', lambda m: f'{m[1]}="{ATTRS.get(m[2], m[2])}"', body)
    body = body.replace("\x01", "").replace("\x02", "")

    # 3) cabecera
    head = one(r'<html lang="en">', '<html lang="es">', head, f"{source} <html>")
    head = one(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", head, f"{source} <title>")
    head = one(r'(<meta name="description"\s+content=")[^"]*"', lambda m: f'{m[1]}{html.escape(description)}"', head, f"{source} descripción")
    if 'rel="canonical"' in head:
        head = one(r'(<link rel="canonical" href=")[^"]*"', lambda m: f'{m[1]}{es_url(source)}"', head, f"{source} canonical")
    elif "noindex" not in head:
        raise SystemExit(f"{source}: falta canonical")
    if "noindex" not in head and f'hreflang="es" href="{es_url(source)}"' not in head:
        raise SystemExit(f"{source}: falta el enlace hreflang a {es_url(source)}")

    def ld(match):
        data = translate_json(json.loads(match[2]))
        if data["@type"] == "Service":
            data["url"] = es_url(source)
        if data["@type"] in ("FAQPage", "Service"):
            data = {"@context": data.pop("@context"), "@type": data.pop("@type"),
                    **({"inLanguage": "es"} if "mainEntity" in data else {}), **data}
        return f"{match[1]}\n{json.dumps(data, ensure_ascii=False, indent=2)}\n{match[3]}"

    head = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, head, flags=re.S)

    # 4) enlaces: a la versión en español si existe; el resto, desde la raíz del sitio
    def link(match):
        attr, url = match.groups()
        if re.match(r"(https?:|mailto:|tel:|#|data:)", url):
            return match[0]
        path = url.lstrip("/")
        if not (ROOT / path.split("?")[0]).is_file():
            raise SystemExit(f"{source}: enlace a un archivo que no existe: {url}")
        return f'{attr}="/es/{PAGES[path][0]}"' if path in PAGES else f'{attr}="/{path}"'

    text = re.sub(r'\b(href|src|action)="([^"]*)"', link, head + body)
    text = one(r'data-other="/es/[^"]*"', f'data-other="/{"" if source == "index.html" else source}"', text, f"{source} botón de idioma")
    note = f"<!-- Generada por scripts/paginas_es.py desde {source}. No la edites a mano. -->"
    return text.replace("<!doctype html>", f"<!doctype html>\n{note}", 1)


def main():
    pages = {PAGES[s][0]: build(s) for s in PAGES}
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for source in PAGES:
        listed = f"<loc>{es_url(source)}</loc>" in sitemap
        if listed == source.startswith("thanks"):
            raise SystemExit(f"sitemap.xml: revisa {es_url(source)}")
    old = {p.name: p.read_text(encoding="utf-8") for p in OUT.glob("*.html")} if OUT.is_dir() else {}
    if "--check" in sys.argv[1:]:
        stale = sorted(n for n in pages.keys() | old.keys() if pages.get(n) != old.get(n))
        if stale:
            raise SystemExit(f"es/ no está al día: {', '.join(stale)}. Ejecuta: python3 scripts/paginas_es.py")
        print(f"es/ al día ({len(pages)} páginas)")
        return
    OUT.mkdir(exist_ok=True)
    for name, text in pages.items():
        (OUT / name).write_text(text, encoding="utf-8")
    extra = sorted(old.keys() - pages.keys())
    print(f"{len(pages)} páginas escritas en es/" + (f"; sobran: {', '.join(extra)}" if extra else ""))


if __name__ == "__main__":
    main()
