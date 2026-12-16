# Legalidad de webs y apps hechas con IA: malas prácticas y cómo hacerlo bien

> ⚖️ **No es asesoría jurídica.** Las obligaciones dependen del país del titular, del de los visitantes y del tipo de negocio. Aquí se resumen los riesgos más comunes según la UE (RGPD, ePrivacy, Ley de Accesibilidad Europea, Reglamento de IA), España (LSSI), EE. UU. (ADA, FTC, CCPA) y algunas sentencias de referencia. Si la web vende, recoge datos o se dirige a la UE o EE. UU., confírmalo con un profesional.

## Por qué la IA falla aquí
- **Nadie se lo pide.** Los generadores añaden analítica, fuentes de Google o vídeos de YouTube que se cargan al abrir la página, y no incluyen aviso de cookies, política de privacidad ni aviso legal salvo que el prompt lo pida.
- **«Lo escribió la IA» no sirve como defensa.** La ley mira **quién publica la web**, no quién escribió el código. Responde el titular.
- Las obligaciones siguen a los **visitantes**, no al servidor. Una web alojada fuera de la UE que recibe visitantes europeos sigue sujeta al RGPD.

Los códigos (L1, L2…) sirven para enlazar con el escáner y con la [checklist](checklist.md).

---

## 🍪 Privacidad, cookies y datos

| # | Mala práctica | Lo correcto |
|---|---|---|
| L1 | **Rastreadores antes del consentimiento**: Google Analytics, Meta Pixel, Hotjar o Clarity se cargan al abrir la página. | En la UE, **nada que no sea estrictamente necesario se carga antes del consentimiento** (cookies y tecnologías parecidas). Carga los scripts **solo después** de que el usuario acepte. Alternativa: analítica sin cookies ni datos personales, alojada por ti (Plausible o Matomo sin cookies), que según el país puede no requerir consentimiento. |
| L2 | **Aviso de cookies con patrones oscuros**: «Aceptar» repetido o destacado y «Rechazar» escondido o en una segunda capa; aviso que no deja rechazar; seguir poniendo cookies después de rechazar. | **«Rechazar todo» en la primera capa, con el mismo tamaño, color y peso visual que «Aceptar todo»** (criterio de la CNIL; el grupo de trabajo del EDPB exige que exista). Opciones por finalidad. Retirar el consentimiento ha de ser igual de fácil que darlo. La CNIL ha multado por esto (por ejemplo, a American Express) y en 2024 ordenó a varias webs corregir sus avisos. |
| L3 | **Recursos de terceros que envían la IP del visitante**: Google Fonts desde el CDN de Google, vídeos de YouTube, mapas de Google Maps, reCAPTCHA o fuentes y scripts de otros CDN. | **Aloja las fuentes y los scripts en tu propio servidor.** En 2022 un tribunal de Múnich condenó a una web por cargar Google Fonts desde Google: la IP es un dato personal y se cedía sin consentimiento. En los vídeos y mapas, muestra primero una **vista previa con un botón** («Cargar vídeo de YouTube») y carga el contenido solo al pulsar. Para YouTube, usa `youtube-nocookie.com`. |
| L4 | **Sin política de privacidad**, o con una **genérica escrita por IA** que no describe lo que la web hace de verdad. | Una política de privacidad **escrita a partir de los datos reales**: qué datos recoges, para qué, con qué base legal, durante cuánto tiempo, con quién los compartes (hosting, analítica, correo), si salen del país, y cómo ejercer los derechos. Enlázala desde el pie de página y desde cada formulario. Revísala cada vez que añadas un servicio de terceros. |
| L5 | **Formularios que recogen datos sin informar**, con **casillas premarcadas** («Acepto recibir ofertas» ya marcada) o con el consentimiento para marketing mezclado con la aceptación de las condiciones. | **Casillas desmarcadas por defecto**: el TJUE (caso *Planet49*, 2019) dijo que una casilla premarcada no es consentimiento válido. Consentimientos **separados por finalidad**. Texto informativo breve junto al formulario, con enlace a la política. Pide **solo los datos necesarios**. Para newsletters, doble confirmación por correo (*double opt-in*) como prueba del consentimiento. |
| L6 | **Ignorar las peticiones de no vender o no compartir datos** (California y otros estados de EE. UU.). | Si aplica la CCPA, ofrece el enlace «No vender ni compartir mi información» y **respeta la señal Global Privacy Control (GPC)** del navegador. La fiscalía de California multó a Sephora con 1,2 M$ por no hacerlo. |
| L7 | **Datos personales mal protegidos** (y lo que hace el código con ellos: [privacidad-tecnica.md](privacidad-tecnica.md), L16–L31): claves escritas en el código, bases de datos abiertas, contraseñas sin hash. | Los fallos de seguridad son también un problema legal: el RGPD obliga a notificar las brechas en un plazo de 72 h. Aplica [codigo-buenas-practicas.md](codigo-buenas-practicas.md) (S1–S10), guarda los datos solo el tiempo necesario y borra los que no uses. |

## 🏢 Identificación y venta

| # | Mala práctica | Lo correcto |
|---|---|---|
| L8 | **No se sabe quién está detrás de la web**: falta el aviso legal o *Impressum*. | En la UE, una web con actividad económica debe **identificar al titular**: nombre o razón social, NIF/CIF, domicilio, correo de contacto y, si aplica, el registro mercantil o el colegio profesional. En España lo exige el artículo 10 de la LSSI; en Alemania, el *Impressum*. Un blog personal que no recoge datos ni vende puede no necesitarlo. |
| L9 | **Tienda sin información obligatoria**: precios sin impuestos, sin costes de envío, sin condiciones ni derecho de desistimiento. | Si vendes a consumidores de la UE: precio final con impuestos, gastos de envío antes de pagar, condiciones de venta, **14 días de desistimiento** (con sus excepciones) y botón de pago con un texto claro («Pagar» o «Comprar ahora»). *Es práctica habitual de consumo en la UE; no se verificó en detalle en esta investigación.* |

## 📝 Contenido y propiedad intelectual

| # | Mala práctica | Lo correcto |
|---|---|---|
| L10 | **Reseñas, testimonios o cifras inventados**, incluidos los generados por IA («María G., clienta feliz», «+10.000 clientes»). | **Solo reseñas reales y verificables.** Desde octubre de 2024, una norma de la FTC (EE. UU.) prohíbe las reseñas y testimonios falsos, también los generados por IA, con multas de hasta ~51.744 $ por infracción. En la UE, las prácticas comerciales engañosas también están prohibidas. Mientras no haya reseñas reales, **no pongas ninguna**. |
| L11 | **Imágenes, fuentes, iconos o textos sin licencia**: fotos sacadas de Google, logos de otras marcas, fuentes comerciales, textos copiados. | Usa material **propio o con una licencia que lo permita** (Unsplash/Pexels según sus condiciones, fuentes con licencia OFL, iconos MIT o ISC) y guarda constancia de la licencia. Ojo con las imágenes generadas por IA: la Oficina de Copyright de EE. UU. no registra obras sin autoría humana, así que **puede que no sean tuyas en exclusiva**; tampoco deben imitar marcas, personas reales ni obras protegidas. |
| L12 | **Código con licencia copyleft copiado sin cumplirla**: la IA reproduce fragmentos GPL y borra el aviso de licencia. | Revisa las dependencias y los fragmentos largos con un analizador de licencias (FOSSA, ScanCode, OSS Review Toolkit). Respeta los avisos de copyright, y si usas código GPL o AGPL, cumple sus obligaciones o sustitúyelo. Un estudio de 2025 muestra que ChatGPT puede reproducir código copyleft. |
| L13 | **Chatbot o contenido de IA sin avisar**: un asistente que parece una persona, *deepfakes*, textos de interés público generados sin indicarlo. | **Reglamento de IA de la UE, artículo 50 (aplicable desde el 2 de agosto de 2026):** hay que **avisar de que se está hablando con una IA**, salvo que sea evidente, y **etiquetar** los *deepfakes* y los textos de interés público generados por IA. Una línea visible basta: «Asistente automático con IA». La parte técnica (inyección, límites, datos al proveedor, respuestas inventadas) está en [apps-llm.md](apps-llm.md). Multas de hasta 15 M€ o el 3 % de la facturación. |

## ♿ Accesibilidad como obligación legal

| # | Mala práctica | Lo correcto |
|---|---|---|
| L14 | **Web inaccesible**: sin teclado, sin `alt`, poco contraste, formularios sin etiqueta. | **WCAG 2.1/2.2 AA** como objetivo (EN 301 549 en la UE). Desde el **28 de junio de 2025**, la Ley de Accesibilidad Europea se aplica a muchos servicios digitales para consumidores, como el comercio electrónico y la banca. En EE. UU. se presentaron **más de 3.100 demandas** por accesibilidad web en tribunales federales en 2025 (+27 %), la mayoría contra tiendas online. Ver F4/F5 en [buenas-practicas.md](buenas-practicas.md) y W1–W16 en [accesibilidad.md](accesibilidad.md). |
| L15 | **Confiar en un *overlay* de accesibilidad** (un widget que promete arreglarlo todo). | Los *overlays* **no garantizan el cumplimiento**: se siguen demandando webs que los usan, y la FTC multó con 1 M$ a un proveedor (accessiBe) por promesas engañosas. Arregla el código: HTML semántico, contraste, teclado, etiquetas. Publica una **declaración de accesibilidad** con un contacto para avisar de problemas. |

---

## Lo mínimo para una web pequeña (por ejemplo, un negocio local)
1. **Sin rastreadores ni recursos de terceros que se carguen solos**: fuentes alojadas en tu servidor, sin analítica, o analítica sin cookies, y vídeos o mapas tras un clic.
2. Si no recoges datos ni pones cookies no necesarias, **no hace falta aviso de cookies**. No pongas uno «por si acaso» lleno de patrones oscuros.
3. **Política de privacidad** si hay cualquier formulario, analítica, reservas o newsletter, y **aviso legal** si hay actividad económica en la UE.
4. **Nada inventado**: ni reseñas, ni cifras, ni logos de clientes.
5. **Imágenes y fuentes propias o con licencia**, con constancia de la licencia.
6. **Accesibilidad AA** comprobada, sin *overlays*.
7. Si hay chatbot de IA, **avisar de que es una IA**.
