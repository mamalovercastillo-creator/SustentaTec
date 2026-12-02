from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

# Catálogo local inicial: permite buscar incluso sin conexión a GBIF.
PLANTAS = [
 {"nombre":"Perejil","cientifico":"Petroselinum crispum","tipo":"Aromática y comestible","origen":"Región mediterránea; cultivada en México","descripcion":"Hierba aromática de hojas verdes, muy utilizada para condimentar sopas, salsas y otros platillos.","cuidados":"Luz abundante o semisombra luminosa, sustrato fértil y húmedo sin encharcar. Cosecha hojas externas conforme crece.","usos":"Culinario; sus hojas aportan aroma y sabor.","categoria":"Comestibles"},
 {"nombre":"Cilantro","cientifico":"Coriandrum sativum","tipo":"Aromática y comestible","origen":"Región mediterránea y Asia occidental; ampliamente cultivado","descripcion":"Hierba de hojas delicadas y aroma intenso. Se utilizan sus hojas y semillas en distintas cocinas.","cuidados":"Sol suave o semisombra en climas cálidos, riego regular y suelo con buen drenaje. Puede florecer rápido con calor intenso.","usos":"Hojas y semillas como condimento.","categoria":"Comestibles"},
 {"nombre":"Albahaca","cientifico":"Ocimum basilicum","tipo":"Aromática","origen":"Asia tropical; cultivada en México","descripcion":"Planta aromática de hojas fragantes, muy apreciada en la cocina y en huertos domésticos.","cuidados":"Necesita buena luz, calor moderado, riego cuando la superficie del sustrato comience a secarse y drenaje adecuado.","usos":"Culinario y ornamental.","categoria":"Aromáticas"},
 {"nombre":"Romero","cientifico":"Salvia rosmarinus","tipo":"Aromática","origen":"Región mediterránea; cultivado en México","descripcion":"Arbusto perenne de hojas estrechas y aromáticas. Tolera periodos secos una vez establecido.","cuidados":"Sol directo, suelo muy bien drenado y riego moderado. Evita mantener las raíces constantemente húmedas.","usos":"Condimento, jardín y polinizadores cuando florece.","categoria":"Aromáticas"},
 {"nombre":"Manzanilla","cientifico":"Matricaria chamomilla","tipo":"Herbácea aromática","origen":"Europa y Asia occidental; cultivada en diversas regiones","descripcion":"Planta de flores pequeñas con centro amarillo y pétalos blancos, conocida por su uso tradicional en infusiones.","cuidados":"Sol o semisombra luminosa, suelo ligero y riego moderado sin encharcar.","usos":"Infusiones tradicionales y jardín; los usos medicinales no sustituyen atención médica.","categoria":"Medicinales"},
 {"nombre":"Sábila","cientifico":"Aloe vera","tipo":"Suculenta","origen":"Península arábiga; naturalizada y cultivada en México","descripcion":"Suculenta de hojas carnosas que almacenan agua. El gel se utiliza en productos cosméticos.","cuidados":"Mucha luz, maceta con drenaje y riego espaciado cuando el sustrato se seque. Evita el exceso de agua.","usos":"Ornamental y cosmético. No ingerir preparados caseros: ciertas partes pueden ser tóxicas.","categoria":"Suculentas"},
 {"nombre":"Nopal","cientifico":"Opuntia ficus-indica","tipo":"Cactácea","origen":"México","descripcion":"Cactácea de pencas carnosas, importante en la alimentación, la cultura y los paisajes mexicanos.","cuidados":"Sol abundante, sustrato arenoso o con buen drenaje y riego escaso una vez establecido.","usos":"Alimentario, cercos vivos y refugio para fauna.","categoria":"Flora mexicana"},
 {"nombre":"Maguey","cientifico":"Agave spp.","tipo":"Suculenta","origen":"América; México es centro importante de diversidad","descripcion":"Planta en roseta con hojas carnosas. Diversas especies tienen usos culturales, alimentarios y artesanales.","cuidados":"Luz abundante y drenaje excelente. Los requerimientos cambian según la especie y la región.","usos":"Fibras, alimentos y otros aprovechamientos tradicionales; evitar extraer ejemplares silvestres.","categoria":"Flora mexicana"},
 {"nombre":"Dalia","cientifico":"Dahlia spp.","tipo":"Ornamental","origen":"México y Centroamérica","descripcion":"Género de plantas con flores muy variadas en forma, tamaño y color. La dalia es la flor nacional de México.","cuidados":"Buena iluminación, suelo fértil con drenaje y riego regular sin saturar el suelo.","usos":"Ornamental y valor cultural.","categoria":"Flora mexicana"},
 {"nombre":"Cempasúchil","cientifico":"Tagetes erecta","tipo":"Ornamental y cultural","origen":"México y otras regiones de América","descripcion":"Planta de flores amarillas o anaranjadas vinculada a celebraciones y tradiciones mexicanas.","cuidados":"Sol directo, suelo con buen drenaje y riego moderado. Retirar flores marchitas puede prolongar la floración.","usos":"Ornamental y cultural; atrae insectos visitantes florales.","categoria":"Flora mexicana"},
 {"nombre":"Ahuehuete","cientifico":"Taxodium mucronatum","tipo":"Árbol","origen":"México y Mesoamérica","descripcion":"Árbol emblemático que suele desarrollarse cerca de ríos y cuerpos de agua; puede alcanzar gran tamaño y longevidad.","cuidados":"Requiere espacio amplio y disponibilidad de agua; no es adecuado para macetas pequeñas.","usos":"Sombra, paisaje y hábitat para fauna.","categoria":"Árboles"},
 {"nombre":"Vainilla","cientifico":"Vanilla planifolia","tipo":"Orquídea trepadora","origen":"Mesoamérica","descripcion":"Orquídea trepadora de la que se obtiene la vainilla utilizada como aromatizante.","cuidados":"Ambiente cálido y húmedo, luz filtrada, soporte para trepar y manejo especializado.","usos":"Aromatizante alimentario y cultivo tradicional.","categoria":"Flora mexicana"},
 {"nombre":"Maíz","cientifico":"Zea mays","tipo":"Cereal","origen":"México","descripcion":"Cultivo domesticado en México, fundamental para la alimentación y la cultura de numerosas comunidades.","cuidados":"Sol directo, suelo fértil, espacio y agua suficiente durante el desarrollo.","usos":"Alimentación, forraje y diversidad de variedades nativas.","categoria":"Comestibles"},
 {"nombre":"Frijol","cientifico":"Phaseolus vulgaris","tipo":"Leguminosa","origen":"América; domesticado en Mesoamérica y los Andes","descripcion":"Planta leguminosa que produce vainas con semillas ricas en proteína vegetal.","cuidados":"Sol, suelo con drenaje y riego constante sin encharcar. Algunas variedades necesitan soporte.","usos":"Alimentario y rotación de cultivos.","categoria":"Comestibles"},
 {"nombre":"Calabaza","cientifico":"Cucurbita spp.","tipo":"Hortaliza rastrera o trepadora","origen":"América; varias especies domesticadas en Mesoamérica","descripcion":"Plantas de hojas amplias y flores grandes; sus frutos y flores se aprovechan en la cocina.","cuidados":"Sol abundante, espacio para extenderse, suelo fértil y riego regular.","usos":"Alimentario y parte de sistemas tradicionales como la milpa.","categoria":"Comestibles"},
 {"nombre":"Lavanda","cientifico":"Lavandula angustifolia","tipo":"Aromática ornamental","origen":"Región mediterránea","descripcion":"Arbusto aromático de flores violetas, apreciado en jardines y perfumería.","cuidados":"Sol directo y suelo con excelente drenaje. Evita riego excesivo y humedad permanente.","usos":"Ornamental y perfumería.","categoria":"Aromáticas"},
 {"nombre":"Bugambilia","cientifico":"Bougainvillea spp.","tipo":"Trepadora ornamental","origen":"América del Sur; ampliamente cultivada en México","descripcion":"Planta trepadora o arbustiva con brácteas coloridas que rodean flores pequeñas.","cuidados":"Sol abundante, suelo drenado y riego moderado una vez establecida.","usos":"Ornamental y jardinería.","categoria":"Ornamentales"},
 {"nombre":"Monstera","cientifico":"Monstera deliciosa","tipo":"Tropical de interior","origen":"América tropical; nativa de regiones de México y Centroamérica","descripcion":"Planta de hojas grandes que desarrollan perforaciones características al madurar.","cuidados":"Luz indirecta brillante, sustrato aireado y riego cuando la capa superior se seque.","usos":"Ornamental; mantener fuera del alcance de mascotas que puedan masticarla.","categoria":"Ornamentales"},
 {"nombre":"Orquídea","cientifico":"Orchidaceae","tipo":"Familia de plantas con flor","origen":"Distribución mundial; México tiene numerosas especies nativas","descripcion":"Familia muy diversa de plantas con flores especializadas. Sus necesidades varían mucho entre especies.","cuidados":"Identifica primero la especie. Muchas requieren ventilación, luz filtrada y sustrato especial; no todas se cuidan igual.","usos":"Ornamental y ecológico; no comprar ejemplares extraídos ilegalmente.","categoria":"Ornamentales"},
 {"nombre":"Rosa","cientifico":"Rosa spp.","tipo":"Arbusto ornamental","origen":"Principalmente regiones templadas del hemisferio norte","descripcion":"Género de arbustos conocidos por sus flores y diversidad de colores y aromas.","cuidados":"Luz solar, poda adecuada, riego en la base y vigilancia de plagas.","usos":"Ornamental, perfumería y flor de corte.","categoria":"Ornamentales"},
 {"nombre":"Girasol","cientifico":"Helianthus annuus","tipo":"Herbácea anual","origen":"América del Norte; cultivado mundialmente","descripcion":"Planta alta con inflorescencia grande que produce semillas aprovechadas como alimento y aceite.","cuidados":"Sol directo, espacio suficiente y riego regular durante el crecimiento.","usos":"Alimentario, ornamental y recurso para polinizadores.","categoria":"Comestibles"},
 {"nombre":"Menta","cientifico":"Mentha spp.","tipo":"Aromática","origen":"Europa, Asia y África; cultivada ampliamente","descripcion":"Hierba aromática de crecimiento vigoroso, utilizada en bebidas y preparaciones culinarias.","cuidados":"Semisombra o sol suave, humedad constante sin encharcar. Conviene cultivarla en maceta porque se extiende.","usos":"Culinario y aromático.","categoria":"Aromáticas"},
 {"nombre":"Tomate","cientifico":"Solanum lycopersicum","tipo":"Hortaliza","origen":"Domesticado en América; historia de domesticación vinculada a Mesoamérica y los Andes","descripcion":"Planta de fruto comestible muy utilizada en la cocina mexicana y mundial.","cuidados":"Sol directo, suelo fértil, riego regular en la base y tutor en variedades de crecimiento alto.","usos":"Alimentario.","categoria":"Comestibles"},
 {"nombre":"Chile","cientifico":"Capsicum spp.","tipo":"Hortaliza","origen":"América; México es centro importante de diversidad y uso","descripcion":"Género que incluye numerosos chiles con distintos sabores, tamaños y niveles de picor.","cuidados":"Sol, calor, sustrato drenado y riego regular evitando encharcamientos.","usos":"Alimentario y cultural.","categoria":"Comestibles"},
 {"nombre":"Epazote","cientifico":"Dysphania ambrosioides","tipo":"Aromática","origen":"América; tradicional en México","descripcion":"Hierba aromática utilizada en la cocina mexicana, especialmente en algunos guisos y preparaciones con frijoles.","cuidados":"Sol o semisombra, suelo drenado y riego moderado. Evita consumir aceites esenciales o dosis concentradas.","usos":"Condimento tradicional; el consumo excesivo puede ser perjudicial.","categoria":"Aromáticas"},
 {"nombre":"Cacao","cientifico":"Theobroma cacao","tipo":"Árbol tropical","origen":"América tropical; historia de uso antiguo en Mesoamérica","descripcion":"Árbol tropical cuyas semillas se utilizan para elaborar cacao y chocolate.","cuidados":"Clima cálido y húmedo, sombra parcial, suelo rico y humedad constante sin encharcar.","usos":"Alimentario, cultural y agroforestal.","categoria":"Flora mexicana"},
 {"nombre":"Ceiba","cientifico":"Ceiba pentandra","tipo":"Árbol tropical","origen":"Trópicos de América y África","descripcion":"Árbol de gran tamaño y tronco robusto, importante en paisajes tropicales y relatos culturales mesoamericanos.","cuidados":"Necesita espacio amplio, clima adecuado y suelo profundo; no es para jardines pequeños.","usos":"Hábitat, sombra y valor cultural.","categoria":"Árboles"},
 {"nombre":"Guayabo","cientifico":"Psidium guajava","tipo":"Árbol frutal","origen":"América tropical","descripcion":"Árbol o arbusto que produce guayabas aromáticas y nutritivas.","cuidados":"Sol, suelo drenado y riego durante establecimiento y fructificación.","usos":"Fruta comestible y alimento para fauna.","categoria":"Árboles"},
 {"nombre":"Jacaranda","cientifico":"Jacaranda mimosifolia","tipo":"Árbol ornamental","origen":"Sudamérica; ampliamente plantado en México","descripcion":"Árbol conocido por sus racimos de flores violetas y su uso en arbolado urbano.","cuidados":"Sol directo y espacio para desarrollar copa y raíces; considera el clima local antes de plantarlo.","usos":"Ornamental y sombra.","categoria":"Árboles"},
 {"nombre":"Pino","cientifico":"Pinus spp.","tipo":"Árbol conífero","origen":"Hemisferio norte y Centroamérica; México posee gran diversidad de especies","descripcion":"Grupo de árboles con hojas aciculares y conos. Muchas especies forman bosques templados mexicanos.","cuidados":"Los cuidados dependen de la especie y altitud; necesita espacio, suelo adecuado y condiciones regionales.","usos":"Ecosistemas forestales, madera y captura de carbono.","categoria":"Árboles"},
 {"nombre":"Helecho","cientifico":"Polypodiopsida","tipo":"Planta sin flor","origen":"Distribución mundial","descripcion":"Grupo de plantas que se reproducen por esporas y suelen tener frondes divididas.","cuidados":"Muchas especies prefieren humedad ambiental, sombra o luz filtrada y sustrato húmedo con drenaje.","usos":"Ornamental y ecológico.","categoria":"Ornamentales"}
]

ARTICULOS = [{'categoria': 'Residuos',
  'titulo': 'Reducir antes que reciclar',
  'resumen': 'La prevención de residuos empieza antes de comprar.',
  'detalle': 'La generación de residuos implica consumo de materias primas, energía y agua. La prevención '
             'consiste en evitar que los materiales se conviertan en basura. Reutilizar y reciclar son '
             'estrategias complementarias, pero no sustituyen la reducción del consumo.\n'
             '\n'
             'En la universidad, las botellas desechables, envolturas y hojas impresas pueden reducirse '
             'mediante termos, recipientes duraderos y documentos digitales. La separación debe seguir las '
             'reglas del servicio de recolección local. Los materiales reciclables deben mantenerse limpios '
             'y secos cuando corresponda.\n'
             '\n'
             'Acción en el Tec: Durante una semana registra los residuos de tu grupo, identifica los más '
             'frecuentes y propone una alternativa reutilizable. Compara los resultados la semana siguiente.',
  'fuente': 'SEMARNAT',
  'url': 'https://www.gob.mx/semarnat'},
 {'categoria': 'Residuos',
  'titulo': 'Composta: transformar residuos orgánicos',
  'resumen': 'Los restos vegetales pueden regresar al suelo como materia orgánica.',
  'detalle': 'El compostaje es un proceso biológico en el que microorganismos descomponen materia orgánica '
             'en presencia de oxígeno. Una mezcla equilibrada de materiales húmedos, como restos de frutas y '
             'verduras, y secos, como hojas y cartón sin recubrimiento, facilita el proceso.\n'
             '\n'
             'La mezcla necesita aireación y humedad moderada. En una compostera escolar sencilla conviene '
             'evitar carnes, grasas y lácteos para reducir olores y plagas. La composta madura puede mejorar '
             'la estructura del suelo, aunque no reemplaza automáticamente todos los fertilizantes.\n'
             '\n'
             'Acción en el Tec: Organiza un punto de recolección de restos vegetales con autorización '
             'escolar. Registra el material incorporado y revisa semanalmente la humedad y los olores.',
  'fuente': 'FAO',
  'url': 'https://www.fao.org/soils-portal/es/'},
 {'categoria': 'Agua',
  'titulo': 'Cada gota cuenta en el campus',
  'resumen': 'Ahorrar agua requiere hábitos y mantenimiento.',
  'detalle': 'El agua dulce disponible para uso humano es limitada y su distribución es desigual. Captarla, '
             'tratarla y transportarla requiere infraestructura y energía. Por eso el desperdicio también '
             'tiene consecuencias económicas y ambientales.\n'
             '\n'
             'Cerrar llaves mientras no se utilizan, reportar fugas y ajustar el riego a las necesidades de '
             'las plantas son medidas sencillas. El agua de lluvia puede aprovecharse para ciertos usos no '
             'potables si existe un sistema adecuado; no debe suponerse que es segura para beber.\n'
             '\n'
             'Acción en el Tec: Identifica fugas visibles en los baños y áreas verdes, registra su ubicación '
             'y comunícalas al personal responsable. Evita intervenir instalaciones sin autorización.',
  'fuente': 'CONAGUA',
  'url': 'https://www.gob.mx/conagua'},
 {'categoria': 'Energía',
  'titulo': 'Eficiencia energética en la universidad',
  'resumen': 'Consumir menos electricidad sin sacrificar el aprendizaje.',
  'detalle': 'La eficiencia energética consiste en obtener el mismo servicio utilizando menos energía. El '
             'consumo eléctrico depende de la potencia de los equipos y del tiempo que permanecen '
             'funcionando. Un equipo de 100 W encendido durante cinco horas utiliza 0.5 kWh.\n'
             '\n'
             'Aprovechar la iluminación natural, apagar proyectores al terminar y configurar el modo de '
             'suspensión de las computadoras son acciones útiles. La sustitución de lámparas por LED puede '
             'reducir el consumo de iluminación cuando se eligen equipos apropiados.\n'
             '\n'
             'Acción en el Tec: Elabora un inventario de equipos de un aula y estima su consumo '
             'multiplicando potencia en kW por horas de uso. Compara dos escenarios de funcionamiento.',
  'fuente': 'CONUEE',
  'url': 'https://www.gob.mx/conuee'},
 {'categoria': 'Tecnología',
  'titulo': 'Tecnología sustentable y residuos electrónicos',
  'resumen': 'Prolongar la vida útil de los dispositivos también protege el ambiente.',
  'detalle': 'La fabricación de dispositivos electrónicos requiere minerales, energía y procesos '
             'industriales. Cuando un equipo se desecha, sus componentes pueden contener materiales '
             'recuperables y sustancias que necesitan manejo especializado.\n'
             '\n'
             'Reparar, actualizar y reutilizar equipos cuando sea viable reduce la necesidad de '
             'reemplazarlos. Las baterías y aparatos electrónicos no deben mezclarse indiscriminadamente con '
             'residuos comunes. Antes de entregar un dispositivo, protege o elimina tus datos personales.\n'
             '\n'
             'Acción en el Tec: Propón una campaña de acopio con un gestor autorizado y difunde '
             'instrucciones claras. No desmontes baterías ni componentes peligrosos.',
  'fuente': 'UIT',
  'url': 'https://www.itu.int/'},
 {'categoria': 'Flora mexicana',
  'titulo': 'México y su diversidad vegetal',
  'resumen': 'Conocer las plantas nativas ayuda a conservar los ecosistemas.',
  'detalle': 'México alberga una gran diversidad biológica debido a su ubicación geográfica, relieve y '
             'variedad de climas. Los bosques, selvas y matorrales ofrecen condiciones distintas para '
             'numerosas especies vegetales. Algunas son endémicas, es decir, su distribución natural está '
             'restringida a una región.\n'
             '\n'
             'Las plantas contribuyen a la formación de suelos, al almacenamiento de carbono y al '
             'mantenimiento de hábitats. La pérdida y fragmentación de ecosistemas amenazan estas funciones. '
             'Plantar especies nativas adecuadas al sitio puede apoyar la biodiversidad, pero no sustituye '
             'la protección de los ecosistemas existentes.\n'
             '\n'
             'Acción en el Tec: Consulta EncicloVida para identificar plantas de Veracruz y prepara fichas '
             'de observación sin extraer ejemplares silvestres.',
  'fuente': 'CONABIO',
  'url': 'https://www.biodiversidad.gob.mx/'},
 {'categoria': 'Comunidad',
  'titulo': 'Jardines para polinizadores',
  'resumen': 'Un espacio verde puede ofrecer alimento a insectos y otros animales.',
  'detalle': 'La polinización permite la transferencia de polen y favorece la reproducción de muchas plantas '
             'con flores. Abejas, mariposas, moscas, aves y murciélagos participan en este proceso según la '
             'especie vegetal.\n'
             '\n'
             'Un jardín con plantas apropiadas para la región y floraciones en distintas épocas puede '
             'ofrecer recursos a los polinizadores. Conviene evitar el uso indiscriminado de plaguicidas y '
             'conservar espacios de refugio. No todas las plantas ornamentales ofrecen los mismos recursos.\n'
             '\n'
             'Acción en el Tec: Diseña un jardín escolar con especies verificadas para el clima local. '
             'Observa los visitantes florales sin capturarlos y registra los cambios durante el semestre.',
  'fuente': 'CONABIO',
  'url': 'https://www.biodiversidad.gob.mx/'},
 {'categoria': 'Comunidad',
  'titulo': 'Cambio climático: acciones desde la escuela',
  'resumen': 'La mitigación y la adaptación son tareas complementarias.',
  'detalle': 'El cambio climático actual está impulsado principalmente por las emisiones humanas de gases de '
             'efecto invernadero. La quema de combustibles fósiles y los cambios de uso del suelo '
             'contribuyen al calentamiento global. Sus efectos incluyen cambios en temperaturas y patrones '
             'de precipitación.\n'
             '\n'
             'La mitigación busca reducir emisiones, mientras que la adaptación busca disminuir los daños '
             'asociados a los impactos climáticos. En una escuela, el ahorro energético, la movilidad '
             'compartida cuando sea posible y la protección de áreas verdes pueden contribuir a estos '
             'objetivos.\n'
             '\n'
             'Acción en el Tec: Elige una acción medible para tu grupo, establece una meta y registra los '
             'avances. Una iniciativa escolar es más útil cuando se mantiene en el tiempo y se evalúa.',
  'fuente': 'ONU',
  'url': 'https://www.un.org/es/climatechange'}]

@app.route("/")
def inicio():
    return render_template("index.html", articulos=ARTICULOS)

@app.route("/api/plantas")
def buscar_plantas():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify({"resultados": [], "fuente": "catálogo local"})
    q_norm = q.casefold()
    locales = [p for p in PLANTAS if q_norm in " ".join(str(v) for v in p.values()).casefold()]
    encontrados = {p["cientifico"]: p for p in locales}

    # Consulta GBIF para ampliar la búsqueda a especies registradas mundialmente.
    # Si no hay conexión, el catálogo local sigue funcionando.
    try:
        respuesta = requests.get(
            "https://api.gbif.org/v1/species/search",
            params={"q": q, "rank": "SPECIES", "highertaxon_key": 6, "status": "ACCEPTED", "limit": 12},
            timeout=4
        )
        respuesta.raise_for_status()
        for item in respuesta.json().get("results", []):
            nombre = item.get("canonicalName") or item.get("scientificName")
            if not nombre:
                continue
            key = item.get("scientificName") or nombre
            if key not in encontrados:
                encontrados[key] = {
                    "nombre": item.get("vernacularName") or nombre,
                    "cientifico": nombre,
                    "tipo": "Especie vegetal",
                    "origen": "Registro taxonómico internacional; distribución por verificar",
                    "descripcion": "Registro encontrado en GBIF. El nombre común puede variar según el país y la región.",
                    "cuidados": "Los cuidados dependen de la especie y su ambiente natural. Busca una ficha local confiable antes de cultivarla.",
                    "usos": "No se asignan usos sin una fuente específica.",
                    "categoria": "Resultados internacionales",
                    "gbif": item.get("key")
                }
    except (requests.RequestException, ValueError):
        pass

    return jsonify({"resultados": list(encontrados.values())[:24],
                    "fuente": "catálogo SustentaTec y GBIF cuando hay conexión"})

@app.route("/api/plantas/todas")
def todas_plantas():
    return jsonify({"resultados": PLANTAS})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
