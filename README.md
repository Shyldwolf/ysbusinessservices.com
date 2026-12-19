# YS Business Services — Website

Sitio estático multipágina para **YS Business Services LLC** (ysbusinessservices.com), construido en **HTML/CSS/JS puro**, con toggle de idioma (`lang.js`) y funnels de captura de leads conectados al CRM de [ys-agency-os](https://github.com/Shyldwolf/-ys-agency-os).

## Páginas
- **Principales:** Home, Services, About, Our Story (antes "Testimonials"), FAQs, Contact, Nationwide (servicio remoto), Privacy, Terms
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

## Correr localmente
Abre `index.html` en el navegador. Los formularios (Netlify Forms) y el webhook solo funcionan en el sitio desplegado, no en local.
