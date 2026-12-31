# YS Business Services — Website

Sitio estático multipágina para **YS Business Services LLC** (ysbusinessservices.com), construido en **HTML/CSS/JS puro**, con toggle de idioma (`lang.js`) y funnels de captura de leads conectados al CRM de [ys-agency-os](https://github.com/Shyldwolf/-ys-agency-os).

## Páginas
- **Principales:** Home (tiendas latinas), Contractors (la portada anterior), Services, About, Our Story (antes "Testimonials"), FAQs, Contact, Nationwide (servicio remoto), Content Studio (campañas para redes sociales), Privacy, Terms
- **Recursos:** Resources, Resource GBP Guide, Resource Checklist, Article — Get More Calls From Google
- **Funnels de conversión:** Audit (auditoría gratis de Google Business Profile), con sus páginas de agradecimiento (`thanks.html`, `thanks-audit.html`, `thanks-guide.html`)

## Captura de leads
Los formularios de `audit.html` y `contact.html` usan **Netlify Forms**. Además, un webhook saliente de Netlify (Site settings → Forms → Notifications) envía cada submission a `ys-agency-os` (`POST /api/webhook/audit-lead`, autenticado con `AUDIT_WEBHOOK_SECRET`), que crea el lead directamente en el CRM — marcado como inbound, fuera de la automatización de outreach en frío.

## Analytics y SEO
- **Google Analytics 4** (`G-56XRDX79F6`) instalado en todas las páginas.
- **Google Search Console** verificado, sitemap enviado (`sitemap.xml`).
- Redirect 301 de `www` → dominio sin `www` (`_redirects`, Netlify) + `<link rel="canonical">` en cada página, para evitar indexación duplicada.

## Tech
- HTML / CSS / JavaScript vanilla
- Toggle de idioma EN/ES (`lang.js`)
- Hosting: Netlify

## Textos en dos idiomas
Cada texto lleva `data-en` y `data-es`, y **el inglés va también escrito dentro de la etiqueta**, para que lo lean los buscadores y otras herramientas que no ejecutan JavaScript. Al cambiar un texto, cambia los tres:

```html
<h2 data-en="Services" data-es="Servicios">Services</h2>
```

### Páginas en español (`es/`)
Cada página en inglés (menos Privacy, Terms y las de Stubb) tiene su versión en español con dirección propia, por ejemplo `services.html` → `/es/servicios`. Se generan con un script y **no se editan a mano**:

```bash
python3 scripts/paginas_es.py          # después de cambiar cualquier texto, enlace o diseño
python3 scripts/paginas_es.py --check  # avisa si es/ no está al día
```

- Los textos salen de `data-es`. Los títulos, descripciones, `alt` y datos para buscadores en español están en el script, que se detiene si falta una traducción.
- Al agregar una página: súmala a `PAGES` en el script, pon `data-other` en su botón de idioma, los tres `hreflang` en la cabecera y su dirección en español en `sitemap.xml`.
- Los `name` y `value` de los formularios son iguales en los dos idiomas, porque el CRM los lee.
- El botón EN/ES lleva a la misma página en el otro idioma. En las páginas sin versión en español cambia los textos ahí mismo.

## Correr localmente
Ejecuta `python3 -m http.server` en esta carpeta y abre `http://localhost:8000`. Los formularios (Netlify Forms) y el webhook solo funcionan en el sitio desplegado, no en local.
