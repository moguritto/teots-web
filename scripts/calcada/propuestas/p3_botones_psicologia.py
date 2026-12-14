"""Destinos para los 4 botones de /psicologia/ que apuntaban a anclas inexistentes.
Están en una sección oculta en todos los tamaños: solo importa si se vuelve a mostrar.
SOBRE MÍ → Sobre mí · PSICOTERAPIA → sección «Psicología» (proceso en dos partes) · MEDITACIÓN → Meditación · FAQ'S → Contacto."""


def aplicar(html, dest, rp):
    if dest != 'psicologia/':
        return html
    for viejo, nuevo in (('href="#project"', f'href="{rp}sobre-mi/"'), ('href="#team"', 'href="#psicoterapia"'),
                         ('href="#online"', f'href="{rp}meditacion/"'), ('href="#faqs"', f'href="{rp}contacto/"')):
        html = html.replace(viejo, nuevo)
    if 'id="psicoterapia"' not in html:
        html = html.replace('<div class="elementor-element elementor-element-b44493a ',
                            '<div id="psicoterapia" class="elementor-element elementor-element-b44493a ', 1)
    return html
