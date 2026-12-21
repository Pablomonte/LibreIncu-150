"""Agrega la hoja 'Despiece v3' (y 'Notas v3') a una copia de LibreIncu nuevo.xlsx."""
import sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation


ML = "https://www.mercadolibre.com.ar/"
ART = "https://articulo.mercadolibre.com.ar/"

# Etapas de fabricación (orden del manual)
E_CARC = "1 Carcasa"
E_EST = "2 Estructura y bandejas"
E_ROT = "3 Rotación"
E_AIRE = "4 Aire"
E_CAL = "5 Calor y humedad"
E_ELEC = "6 Tablero eléctrico"
E_PM = "7 Puesta en marcha"

# Cada fila: (módulo, ítem, cant, unidad, material / medida de corte, etapa, origen,
#             enlace, precio compra, unidades x pack, notas)
# origen: V1 = Despiece V1 · CAD = LibreIncu_Rediseno_Despiece.FCStd · INTI = planos ALT-INC001
#         · COSTOS = planilla 'Despiece y costos reales' (Google, 15/12/2026) · taller = notas del 11 al 15/12/2026
#         · COMPRAS = hoja Compras · MUEBLE = mueble-cortes.pdf (mueble con cajón superior, 25/11/2026)
#         · planos v3 = Rediseno/planos/ (LI150-V3)
#         · [S] = supuesto, confirmar
R = []
def sec(name): R.append(name)
def row(*a): R.append(a)

sec("Carcasa")
row("Carcasa", "Lateral", 2, "u", "MDF melamina blanco 18 mm, 1104 x 500; entre las tapas", E_CARC, "MUEBLE", "", None, None, "Agujeros según el plano del lateral")
row("Carcasa", "Tapa superior", 1, "u", "MDF melamina blanco 18 mm, 500 x 518; sobre laterales, fondo y frente del cajón; dos bisagras atrás, se levanta para abrir el cajón; sin encolar ni tarugos", E_CARC, "MUEBLE", "", None, None, "Acceso al tablero")
row("Carcasa", "Tapa inferior", 1, "u", "MDF melamina blanco 18 mm, 500 x 500", E_CARC, "MUEBLE", "", None, None, "")
row("Carcasa", "Techo (divisor)", 1, "u", "MDF melamina blanco 18 mm, 464 x 500; entre los laterales; agujero Ø28 del motor y pases al cajón", E_CARC, "MUEBLE", "", None, None, "Separa la cámara del cajón superior")
row("Carcasa", "Frente del cajón", 1, "u", "MDF melamina blanco 18 mm, 464 x 112; entre los laterales", E_CARC, "MUEBLE", "", None, None, "")
row("Carcasa", "Fondo", 1, "u", "MDF melamina blanco 18 mm, 500 x 1122; atornillado por detrás; pase Ø20 del desagote", E_CARC, "MUEBLE", "", None, None, "")
row("Carcasa", "Puerta", 1, "u", "MDF melamina blanco 18 mm, 500 x 1010", E_CARC, "MUEBLE", "", None, None, "")
row("Carcasa", "Perfil U cuerpo A", 2, "u", "Chapa galvanizada 0,5 mm plegada, U 18 x 18; 1104 mm, canto delantero de cada lateral; ala interior cortada 130 arriba", E_CARC, "INTI 01-05 / planos v3", "", None, None, "LI150-V3-01-08")
row("Carcasa", "Perfil U cuerpo B", 1, "u", "Chapa galvanizada 0,5 mm plegada, U 18 x 18; 500 mm, canto delantero de la tapa inferior; ala de arriba cortada 18 en las puntas", E_CARC, "INTI 01-05 / planos v3", "", None, None, "LI150-V3-01-08. El canto delantero del techo no lleva perfil")
row("Carcasa", "Perfil L cuerpo A", 4, "u", "Chapa galvanizada 0,5 mm plegada en ángulo de 20 x 20; largo a definir [S]", E_CARC, "INTI 01-06", "", None, None, "Se usan; cantos y largos a definir para el mueble con cajón")
row("Carcasa", "Perfil L cuerpo B", 2, "u", "Chapa galvanizada 0,5 mm plegada en ángulo de 20 x 20; largo a definir [S]", E_CARC, "INTI 01-06", "", None, None, "Se usan; cantos y largos a definir para el mueble con cajón")
row("Carcasa", "Perfil L cuerpo C", 2, "u", "Chapa galvanizada 0,5 mm plegada en ángulo de 20 x 20; largo a definir [S]", E_CARC, "INTI 01-06", "", None, None, "Se usan; cantos y largos a definir para el mueble con cajón")
row("Carcasa", "Perfil U puerta 1010 mm", 2, "u", "Chapa galvanizada 0,5 mm plegada, U 18 x 18; 1010 mm, cantos largos de la puerta; alas a 45°", E_CARC, "INTI 03-02 / planos v3", "", None, None, "LI150-V3-02-02")
row("Carcasa", "Perfil U puerta 500 mm", 2, "u", "Chapa galvanizada 0,5 mm plegada, U 18 x 18; 500 mm, cantos cortos de la puerta; alas a 45°", E_CARC, "INTI 03-02 / planos v3", "", None, None, "LI150-V3-02-02")
row("Carcasa", "Bisagra de libro 101 mm", 4, "u", "Comercial; 2 de la puerta y 2 de la tapa superior, atrás", E_CARC, "COSTOS / planos v3", "", 1254.47, 1, "Se compraron 6")
row("Carcasa", "Perilla de hoja", 1, "u", "Comercial; en la cara de afuera de la puerta, a media altura y a 40 del canto opuesto a las bisagras [S]; agujero pasante Ø4,5", E_CARC, "COSTOS / planos v3", "", 9300, 30, "La puerta no lleva cierre: apoya en el burlete")
row("Carcasa", "Cadena galvanizada nudo N.13", 1.5, "m", "Entre la puerta y el lateral opuesto: limita la apertura; un tornillo para madera 4 x 16 en cada punta", E_CARC, "COSTOS", "", 2387.55, 1, "Puntos de fijación: marcar en obra")
row("Carcasa", "Pata de goma Ø40 x 20 con arandela", 4, "u", "Comercial; a 40 de los cantos de la tapa inferior", E_CARC, "INTI 01-00 / planos v3", "", None, None, "")
row("Carcasa", "Tornillo para madera 4 x 25 (patas)", 4, "u", "Comercial; por la arandela de la pata, pre-agujero Ø3 x 12", E_CARC, "planos v3", "", None, None, "Largo [S]: verificar con la pata")
row("Carcasa", "Burlete autoadhesivo Diler 20 x 10 mm", 2.9, "m", "2 x 464 + 2 x 974 (marco de la cámara); rollo de 5 m", E_CARC, "COSTOS", "", 6433, 5, "")
row("Carcasa", "Tarugo 8 x 40 mm", 16, "u", "Cortados de varilla de madera de 8 mm; 6 laterales-tapa inferior, 6 laterales-techo, 2 laterales-frente del cajón, 2 frente-techo", E_CARC, "INTI 01-00 / planos v3 / COSTOS", "", 3781, 16, "Según los planos LI150-V3-01. Precio: 5 varillas de 8 mm x 1 m")
row("Carcasa", "Tornillo para madera 4 x 40 (fondo)", 18, "u", "Comercial, cabeza fresada; 6 por lateral, 3 en la tapa inferior y 3 en el techo; avellanado Ø8,5 x 90° en el fondo y pre-agujero Ø3 x 25 en el canto", E_CARC, "planos v3", "", None, None, "Medida [S]")
row("Carcasa", "Tornillo para madera 3,5 x 16 cabeza fresada (bisagras)", 24, "u", "Bisagras de libro: 3 por hoja, 6 por bisagra, 4 bisagras", E_CARC, "propuesta", "", None, None, "[S]: según los agujeros de la bisagra")
row("Carcasa", "Adhesivo de contacto, cola vinílica y esmalte blanco", 1, "conj", "Adhesivo de contacto 500 cc, cola vinílica 1 L (tarugos) y esmalte blanco 500 cc", E_CARC, "COSTOS", "", 30686.44, 1, "")
row("Carcasa", "Silicona vinílica blanca", 1, "u", "Uniones del mueble y el imán de los reed; sin siliconas acéticas cerca de la fuente de calor", E_CARC, "COSTOS / taller", "", None, None, "")

sec("Estructura y bandejas")
row("Estructura", "Soporte de bandeja nacedora", 2, "u", "Perfil L 20 x 20 x 3,2, 420 mm; a 55 mm del piso", E_EST, "CAD", "", None, None, "También sostienen los perfiles L de la budinera")
row("Estructura", "Bandeja nacedora (piso)", 1, "u", "Chapa galvanizada: lateral 0,9 mm + fondo 0,3 mm", E_EST, "INTI 11-00", "", None, None, "V1 decía 8 bandejas nacedoras: parece cantidad de lote")
row("Bandejas", "Tira ranurada de bandeja", 42, "u", "Plástico 0,3 [S], tira de 390 x 35 con 7 ranuras de 18 cada 48,75, de ancho igual al espesor más 0,2; plano LI150-V3-03-02, DXF tira_ranurada_bandeja.dxf", E_EST, "planos v3 / COSTOS", "", None, None, "14 por bandeja, 7 en cada sentido, encastradas: grilla de 8 x 8. Se cortan de plancha de plástico; precio y espesor a definir")
row("Bandejas", "Malla de bandeja", 3, "u", "Malla electrosoldada galvanizada 25 x 25 x Ø2, a medida de bandeja", E_EST, "INTI 09-02", "", None, None, "V1: 'tejido alambre' 20 (sin unidad)")
row("Bandejas", "Fleje une cunas", 3, "u", "Ver fleje-une-cunas.stl", E_EST, "Rediseno", "", None, None, "Cantidad [S]: uno por bandeja")
row("Bandejas", "Cuna / brazos de bandeja", 3, "conj", "Perfil L 10 x 10 x 3,2; brazos 400 mm nominal; agujeros Ø8 a 4,5 mm del borde inferior del ala para los muñones y Ø4,5 a 6,8 mm para el tornillo M4 de la varilla", E_EST, "CAD", "", None, None, "Largo de brazos pendiente de confirmar")
row("Bandejas", "Muñón del eje de bandeja", 6, "u", "Barra de acero Ø8: 3 de 22 mm (lado opuesto) y 3 de 38 mm (lado del husillo), soldados al ala de la cuna; terminan dentro del KFL08, a 1,2 mm del lateral", E_EST, "CAD / MUEBLE", "", None, None, "No atraviesa la bandeja")
row("Bandejas", "Soporte ovalado con rulemán KFL08 8 mm", 6, "u", "Comercial; 2 por eje", E_EST, "CAD / COMPRAS", ML + "soporte-ovalado-con-ruleman-klf08-8mm-x-2u/up/MLAU3043806222", 9500, 1, "Corregido: V1 decía 3. El enlace de Compras es pack x2: elegir pack al comprar")
row("Bandejas", "Sunchos", None, "", "", E_EST, "V1", "", None, None, "Sin cantidad ni uso definido")
row("Bandejas", "Pintura en aerosol para bandejas", 1, "u", "Aerosol 440 cc", E_EST, "COSTOS", "", 7790, 1, "")

sec("Rotación")
row("Rotación", "Motorreductor SP 8-18 12 V 18 rpm", 1, "u", "Comercial; vertical en el cajón, con su brida ovalada de chapa de 0,5 mm atornillada sobre el techo; eje Ø8 h5 hacia abajo, atraviesa brida y techo; 329:1, 3,4 kgf·cm nominal; largo total 110 mm", E_ROT, "V1", ML + "motorreductor-gr-sp8-12v-18-rpm-insumo-electrico-ideal/up/MLAU243588963", 78000, 1, "")
row("Rotación", "Acople 8:8 motor - husillo", 1, "u", "Comercial, Ø8 a Ø8; Ø exterior ≤ 24 (pasa por el Ø28 del techo), con prisioneros", E_ROT, "CAD", "", None, None, "Nuevo: no figuraba en V1")
row("Rotación", "Husillo THSL 8 mm x 400 con su tuerca", 1, "u", "Comercial; vertical, entre los dos soportes KP08; trae una de las dos tuercas del carro", E_ROT, "V1 / COMPRAS", ML + "tornillo-y-tuerca-antijuego-thsl-8mm-largo-40cm-cnc-3d/up/MLAU135317821", 54900, 1, "")
row("Rotación", "Tuerca de bronce para husillo de 8 mm", 1, "u", "Comercial; segunda tuerca del carro; si no tiene agujeros, la sostiene la arandela M8 perforada", E_ROT, "COSTOS", "", 8100, 1, "Una tuerca en cada oreja del carro: la del husillo y esta")
row("Rotación", "Soporte KP08 8 mm", 2, "u", "Comercial; superior e inferior del husillo", E_ROT, "CAD / COMPRAS", ML + "rodamiento-kp08-para-tornillo-thsl-808-3d-kfl-08-8mm-cnc/up/MLAU135006623", 6700, 1, "Corregido: V1 decía 1")
row("Rotación", "Final de carrera V-156-1C25 con rodillo (seguridad)", 2, "u", "Comercial; de plano contra el lateral, detrás del husillo; cortan el giro en los extremos", E_ROT, "CAD", "", None, None, "Nuevo en V1. Falta enlace: el de Compras es de un ME-8111")
row("Rotación", "Sensor magnético reed cableado (posición)", 2, "u", "Comercial, 27 x 14 x 9, con imán; reed sobre taco de 10 mm, imán pegado a la cuna superior", E_ROT, "V1 / INTI 00", ART + "MLA-878544727-sensor-magnetico-para-alarma-puerta-y-ventana-seguridad-_JM", 4200, 1, "Dan la posición de la bandeja; los V-156 quedan como seguridad")
row("Rotación", "Carro portatuercas / corredera", 1, "u", "Chapa de acero 3,2 mm; DXF carro_portatuercas_corredera-Body.dxf; cuellos torcidos 90° y orejas plegadas; agujeros de la brida de la tuerca Ø3,4 para M3", E_ROT, "CAD", "", None, None, "El DXF tiene los agujeros de la brida en Ø3. Las orejas entran 1,7 mm en el lateral (pendiente)")
row("Rotación", "Taco de los reed", 2, "u", "Madera o plástico, 27 x 14 x 10 [S]", E_ROT, "CAD", "", None, None, "Nuevo: separa el reed del lateral y deja 8 mm al imán")
row("Rotación", "Perno del carro", 1, "u", "Acero Ø8 (ranura de 8 mm), 22,4 mm, soldado a la planchuela", E_ROT, "CAD", "", None, None, "")
row("Rotación", "Planchuela del perno del carro", 1, "u", "Planchuela 10 x 3,2 [S], 49,5 mm con punta redondeada; soldada al brazo del husillo de la cuna superior, con el perno 40 mm sobre el eje", E_ROT, "CAD", "", None, None, "Nuevo")
row("Rotación", "Varilla de vínculo", 1, "u", "Planchuela 20 x 3,2, 260 mm [S]; 3 agujeros Ø12,7 con los rulemanes R3ZZ a presión", E_ROT, "CAD", "", None, None, "Medida interpretada de '20x26cm': confirmar")
row("Rotación", "Rulemán R3ZZ (4,76 x 12,7 x 4,98)", 3, "u", "Comercial; uno por bandeja, a presión en la varilla, sobre el tornillo M4 del brazo", E_ROT, "COSTOS", "", 3422.95, 1, "")

sec("Aire")
row("Aire", "Turbina / ventilador 6\" 220 V con rulemán", 1, "u", "Comercial", E_AIRE, "V1", ART + "MLA-603230889-turbina-cooler-extractor-fan-220v-ruleman-6-pulgadas-_JM", 43898, 1, "")
row("Aire", "Chapa soporte del ventilador (plenum superior)", 1, "u", "Chapa 0,5 mm, 494 x 227: 464 de ancho más pestañas de 15 mm plegadas hacia arriba; inclinada 41°", E_AIRE, "CAD / MUEBLE", "", None, None, "Espesor provisorio; las pestañas se fijan a los laterales con 3 autoperforantes por lado")
row("Aire", "Deflector inferior de bandejas", 1, "u", "Aluminio 0,5 mm; desarrollo 494 x 215 (paños 115 / 60 / 40, lengüetas de 15); pliegues 50° y 20°; DXF Deflector_Aire.dxf", E_AIRE, "CAD / MUEBLE", "", None, None, "Nuevo")
row("Aire", "Pieza plástica del ventilador", None, "u", "Medida a confirmar", E_AIRE, "COSTOS / taller", "", None, None, "Falta su plantilla 1:1")

sec("Calor y humedad")
row("Calor", "Resistencia plana 200 W 220 V", 1, "u", "Comercial, 180 x 65", E_CAL, "V1", ART + "MLA-913198984-resistencia-para-incubadora-de-huevos-electrica-200w-220v-_JM", 24000, 1, "Espesor pendiente (4 mm [S])")
row("Calor", "Cable siliconado de alta temperatura 1 mm²", 1.5, "m", "Comercial; conexión de la resistencia", E_CAL, "COMPRAS 24 11", ML + "cable-alta-temperatura-siliconado-1-mm-normalizado-x-metro/up/MLAU286603261", 3000, 1, "Precio por metro")
row("Calor", "Contraplaca de la resistencia", 1, "u", "Acero 1,5 mm; desarrollo 240 x 156,7; 2 plegados de 83° (pestañas de 20 arriba); DXF fuente_calor/contraplaca_desarrollo.dxf", E_CAL, "CAD", "", None, None, "Nuevo. Desarrollo con radio 1,5 y K=0,4 [S]: ajustar a la plegadora")
row("Calor", "Budinera de aluminio 340 x 130 x 62", 1, "u", "Comercial", E_CAL, "V1 / INTI 12-00", ART + "MLA-849023158-budinera-budin-ingles-flanera-aluminio-34cm-pettish-online-_JM", 19800, 1, "Base real pendiente (325 x 115 [S])")
row("Calor", "Perfil L de la budinera", 2, "u", "L 20 x 20 x 2 [S], 462 mm: a lo ancho de la cámara de 464, con 1 mm de juego por punta [S] para sacar la budinera", E_CAL, "CAD / MUEBLE", "", None, None, "Nuevo. Espesor y material pendientes")
row("Calor", "Fusible térmico KSD301 NC 175 °C con orejas", 1, "u", "Comercial; remachado a la punta de la budinera", E_CAL, "V1 / CAD", ML + "protector-termico-termostato-nc-250v-10a-corte-fijo-175/p/MLA69086954", 4000, 1, "Precio: fila sin nombre de V1 en 'Humedad'. Verificar medidas contra la pieza comprada")
row("Calor", "Remache pop aluminio 3,2 x 8", 12, "u", "Comercial; 2 fusible + 4 contraplaca [S] + 4 perfiles L [S] + 2 chapa de impacto [S]", E_CAL, "CAD", "", None, None, "Solo los 2 del fusible están dibujados")
row("Calor", "Conector interlock macho (cable de la resistencia)", 1, "u", "Comercial", E_CAL, "V1", ML + "conector-macho-interlock-pc-220v-3-patas-cable-10-unidades/up/MLAU3919701742", 20959, 10, "Corregido: V1 decía 0,1 y calculaba con el precio del pack")
row("Calor", "Conector interlock hembra de chasis (toma en carcasa)", 1, "u", "Comercial", E_CAL, "V1", ML + "conector-pc-220v-3-patas-chasis-hembra-interlock-10-unidades/up/MLAU3908377597", 19399, 10, "")
row("Calor", "Cable unipolar verde y amarillo 1 mm² (tierra)", 0.5, "m", "Del PE del conector interlock macho a la budinera y a la contraplaca", E_CAL, "propuesta", "", None, None, "Largo [S]")
row("Calor", "Terminal de ojal Ø4 para cable de 1 mm²", 2, "u", "Tierra de la budinera y de la contraplaca", E_CAL, "propuesta", "", None, None, "[S]")
row("Humedad", "Chapa de impacto del agua", 1, "u", "Aluminio 2 mm; desarrollo 435 x 275", E_CAL, "INTI 12-02 / CAD", "", None, None, "V1: 'alumnio 3mm'; se usa 2 mm como el plano. Borde a 298 mm, 1,7 mm bajo el deflector")
row("Humedad", "Bomba de agua 12 V", 1, "u", "Comercial, 98 x 169 mm; en la caja estanca del cajón", E_CAL, "V1", ML + "bomba-presurizadora-kushiro-presion-25k-casa-rodante-color-negro-fase-electrica-12-vcc-frecuencia-1000/p/MLA19685226", 53600, 1, "")
row("Humedad", "Electroválvula 12 V 1/2\"", 1, "u", "Comercial; se sostiene por su salida de 1/2\" en la pared de la caja estanca", E_CAL, "V1", ML + "valvula-solenoide-12v-rosca-macho-12-pulgada-para-riego/p/MLA2110445391", 30000, 1, "")
row("Humedad", "Contratuerca 1/2\" BSP y junta de goma", 1, "conj", "Fijan la salida de la electroválvula a la pared de la caja estanca", E_CAL, "propuesta", "", None, None, "[S]")
row("Humedad", "Salida de tanque (pasamuro) 1/2\" rosca hembra", 1, "u", "Entrada de agua: atraviesa el fondo por el pase PE de Ø22, con tuerca y contratuerca que ajustan contra la madera", E_CAL, "COSTOS / taller", "", 5482, 1, "Rosca útil ≥ 30 mm [S]")
row("Humedad", "Reducción 3/4\" macho a 1/2\" hembra", 1, "u", "Salida de la bomba", E_CAL, "COSTOS / taller", "", 4285, 1, "")
row("Humedad", "Boquilla de niebla Ø6 (pack x3)", 1, "pack", "Comercial", E_CAL, "V1", ML + "boquilla-para-niebla-6mm-refrigeracion-sin-tee-06mm/up/MLAU396279771", 14016, 1, "")
row("Humedad", "Ménsula del aspersor", 1, "u", "Sobre la carcasa", E_CAL, "V1", "", None, None, "V1: 'L para el aspersor'. Reemplaza al INTI 12-03. Medida sin definir")
row("Humedad", "Acople rápido macho 10 mm - hembra 6 mm", 1, "u", "Comercial", E_CAL, "V1", ML + "acople-rapido-neumatico-macho-10mm-conector-hembra-6mm/up/MLAU167120969", 5723, 1, "")
row("Humedad", "Espiga 1/2\" rosca hembra", 1, "u", "Comercial; une la manguera a la rosca de la electroválvula", E_CAL, "V1", "", None, None, "")
row("Humedad", "Manguera 10 mm", None, "m", "", E_CAL, "V1", "", None, None, "Sin largo. El INTI usa poliuretano 8 x 1,25, 700 mm")
row("Humedad", "Abrazadera 1/2\"", 1, "u", "", E_CAL, "V1 / COMPRAS 24 11", "", None, None, "Compras 24 11: «3 chiquitas una grande»")
row("Humedad", "Abrazadera 3/8\"", 3, "u", "", E_CAL, "V1 / COMPRAS 24 11", "", None, None, "Compras 24 11: «3 chiquitas una grande»")
row("Humedad", "Kit de desagüe (aire acondicionado)", 1, "u", "Comercial", E_CAL, "V1", ML + "kit-para-desague-universal-aire-acond-split-58/up/MLAU3915315181", 10000, 1, "Desagote de la caja estanca de bomba y electroválvula")
row("Humedad", "Caja estanca para bomba y electroválvula, con desagote", 1, "u", "Caja IP65 de 200 x 150 x 100 dentro del cajón superior; desagote en el punto más bajo con el kit de desagüe, afuera por el fondo", E_CAL, "COSTOS", "", 49250, 4, "El CAD y los planos usan 300 x 180 x 110 [S]: verificar que entren la bomba (98 x 169) y la electroválvula")

sec("Tablero eléctrico")
row("Eléctrico", "Caja estanca IP65 437 x 285 x 108", 1, "u", "Comercial", E_ELEC, "V1 / COMPRAS", ML + "caja-de-pase-estanca-ip65-pvc-roker-pr1011108-437x285x108mm-color-blanco/p/MLA23904684", 44000, 1, "")
row("Eléctrico", "Enchufe macho 10 A 3 patas", 1, "u", "Comercial", E_ELEC, "V1", ART + "MLA-1508200684-pack-x10-enchufe-ficha-macho-10a-3-patas-negro-_JM", 19795, 10, "")
row("Eléctrico", "Cable TPR 3 x 2,5 mm²", 3, "m", "2 m + 1 m", E_ELEC, "V1", "", None, None, "")
row("Eléctrico", "Prensacable PG13,5 (6 a 11 mm)", 2, "u", "Comercial", E_ELEC, "V1", ML + "prensacable-plastico-78-brinna-6-a-11mm-pg-135-pack-x20/up/MLAU3204751771", 16158, 20, "")
row("Eléctrico", "Disyuntor diferencial 2 x 25 A", 1, "u", "Comercial", E_ELEC, "V1", ML + "disyuntor-diferencial-sica-2x25-amp/up/MLAU4362698034", 40000, 1, "V1: 'revisar link'")
row("Eléctrico", "Térmica 4 A", 2, "u", "Comercial, riel DIN; F2 resistencia y F3 fuente de 12 V", E_ELEC, "COSTOS", "", 8668, 1, "")
row("Eléctrico", "Térmica 1 A", 1, "u", "Comercial, riel DIN; F1 luz y ventilador", E_ELEC, "V1", ART + "MLA-1364995926-termica-unipolar-termomagnetica-1a-1x1-sica-782101-_JM", 8160, 1, "")
row("Eléctrico", "Bornera de neutros riel DIN", 1, "u", "Comercial", E_ELEC, "V1 / COMPRAS", ML + "bornera-distribuidor-baw-barra-riel-din-7-contactos-colores/p/MLA42928031", 7000, 1, "Compras tiene otro enlace (Tosunlux TTK80)")
row("Eléctrico", "Riel DIN 35 mm (1 m)", 1, "u", "Para el disyuntor, las térmicas y la bornera de neutros, en la caja del tablero", E_ELEC, "V1 / COMPRAS 24 11", ML + "riel-din-1-metro-35mm-soporte-p-gabinete-pack-x10u-roker/p/MLA2130513234", 9978, 1, "El enlace es pack x10: elegir pack al comprar")
row("Eléctrico", "PCB Olivia", 1, "u", "", E_ELEC, "V1", "", 40000, 1, "Represupuestar: 20 USD cada una + impuestos")
row("Eléctrico", "Bornera PCB paso 7,62 mm 2 vías 20 A", 10, "u", "Bornes 220 V de la placa; vienen con la placa Olivia", E_ELEC, "COSTOS", "", None, None, "No se compran aparte")
row("Eléctrico", "Fuente switching 12 V 10 A", 1, "u", "Comercial", E_ELEC, "V1", ML + "fuente-switching-metalica-12v-10a-tiras-de-led/up/MLAU140308058", 12900, 1, "")
row("Eléctrico", "Puente H L298N", 1, "u", "Comercial; canal A: motor de rotación; canal B: bomba y electroválvula del humidificador, en un solo sentido", E_ELEC, "V1 / COMPRAS 24 11", ML + "modulo-puente-h-con-l298/p/MLA2039428160", 5500, 1, "")
row("Eléctrico", "Pulsador normal abierto", 1, "u", "Purga de la manguera del humidificador: en la caja del tablero, une VCC 3,3 V de J6 con IN3 del L298N y la bomba anda mientras se aprieta", E_ELEC, "COSTOS", "", 9608, 5, "")
row("Eléctrico", "Resistencia 1 kΩ 1/4 W", 1, "u", "En serie entre Hum/GPIO 17 (J6) e IN3 del L298N: el pulsador de purga lleva IN3 a 3,3 V sin cortocircuitar la salida del ESP32", E_ELEC, "propuesta", "", None, None, "")
row("Eléctrico", "Sensor BME280", 1, "u", "Comercial", E_ELEC, "V1", ML + "modulo-sensor-bme280-presion-temperatura-humedad-arduino-5v/up/MLAU3925191885", 40000, 1, "Salen 15 trayendo de China")
row("Eléctrico", "Cablecanal ranurado 20 x 20 (2 m)", 1, "u", "Comercial", E_ELEC, "V1 / COMPRAS", ML + "cablecanal-ranurado-grueso--20x20mm--gris--2mts/up/MLAU158727130", 12708, 1, "")
row("Eléctrico", "Cable 0,5 mm²", None, "m", "", E_ELEC, "V1", "", None, None, "Sin largo")
row("Eléctrico", "Cable 0,75 mm²", None, "m", "", E_ELEC, "V1", "", None, None, "Sin largo")
row("Eléctrico", "Termocontraible 6,4 mm (rollo 10 m)", 1, "rollo", "Comercial", E_ELEC, "COMPRAS", ML + "rollo-termocontraible-tacsa--64-mm-14--10-mtrs/up/MLAU621807312", None, None, "Nuevo en V1. Rinde para varias incubadoras")
row("Eléctrico", "Conector plug 2,1 x 5,5 macho a bornera", 1, "u", "Comercial (conector de la fuente)", E_ELEC, "V1", ML + "adaptador-plug-macho-21x55-a-bornera-camaras-10-unidades/up/MLAU305287997", None, 10, "")
row("Eléctrico", "Reflector LED 10 W 220 V", 1, "u", "Comercial (luz interior)", E_ELEC, "V1", ART + "MLA-862597264-reflector-led-10w-luz-fria-apto-exterior-800lm-_JM", 5818, 1, "")
row("Eléctrico", "Interruptor de iluminación", 1, "u", "Comercial, tecla común de un punto 10 A", E_ELEC, "V1 / COMPRAS 24 11", "", None, None, "")
row("Eléctrico", "Gabinete de la placa Olivia", 1, "u", "Impresión 3D, Rediseno/gabinete placa.stl", E_ELEC, "planos v3", "", None, None, "LI150-V3-07-01")

# Fijaciones de todo lo que no es carpintería del mueble (la carpintería está en Carcasa).
sec("Tornillería")
row("Tornillería", "Tornillo para madera 4 x 20 cabeza tanque", 12, "u", "KFL08: 2 por soporte, 6 soportes; pre-agujero Ø3 x 12 en el lateral", E_EST, "planos v3", "", None, None, "Largo [S]")
row("Tornillería", "Tornillo para madera 4 x 16 cabeza tanque", 22, "u", "KP08: 2 por soporte (4); cajas del cajón al techo por los agujeros de su fondo, 4 por caja (8); ménsula del aspersor (2); reflector LED (2); fuente, a través de la caja del tablero (4); cadena de la puerta, uno en cada punta (2)", E_ROT, "planos v3", "", None, None, "Pre-agujero Ø3 x 12. [S]: 4 por caja; fuente según sus agujeros")
row("Tornillería", "Tornillo para madera 4 x 25 (bomba)", 4, "u", "Bomba: por sus patas y el fondo de la caja, hasta el techo", E_CAL, "propuesta", "", None, None, "[S]: largo según las patas de la bomba")
row("Tornillería", "Tornillo para madera 3,5 x 16", 2, "u", "Brida del motor al techo", E_ROT, "CAD", "", None, None, "[S]: agujeros Ø3,5 a 48 entre centros; medir la brida")
row("Tornillería", "Tornillo para madera 3 x 20", 6, "u", "Puente H L298N, por sus 4 agujeros Ø3, a través de la caja del tablero (4); toma interlock de chasis (2)", E_ELEC, "propuesta", "", None, None, "[S]: fijación de la toma")
row("Tornillería", "Separador plástico 5 mm", 4, "u", "Bajo el L298N, para que sus soldaduras no apoyen en la caja", E_ELEC, "propuesta", "", None, None, "[S]")
row("Tornillería", "Tornillo para madera 3 x 30", 4, "u", "Reed: 2 cada uno, atraviesan el reed (9) y su taco (10)", E_ROT, "CAD", "", None, None, "Largo [S]: según los agujeros del reed")
row("Tornillería", "Tornillo autorroscante 2,9 x 22", 4, "u", "Finales de carrera V-156: 2 cada uno, por los agujeros Ø3,1 del cuerpo de 10,3; pre-agujero Ø2 en el lateral", E_ROT, "CAD", "", None, None, "[S]: medir los agujeros del final comprado")
row("Tornillería", "Tornillo M3 x 12 con tuerca", 8, "conj", "Tuercas del husillo al carro: 4 por tuerca", E_ROT, "CAD", "", None, None, "")
row("Tornillería", "Arandela plana M3", 8, "u", "Carro: una bajo cada tornillo M3 de las tuercas del husillo", E_ROT, "COSTOS", "", 2424, 100, "")
row("Tornillería", "Arandela M8 perforada (Ø interior 8,5)", 1, "u", "Sostiene contra el carro la tuerca que no tiene agujeros: perforada para sus 4 tornillos M3", E_ROT, "Pablo", "", 5148, 100, "Agujeros según la tuerca y el carro")
row("Tornillería", "Tornillo Allen M4 x 25, tuerca M4 y tuerca autofrenante M4", 3, "conj", "Varilla de vínculo: el tornillo se ajusta al brazo de cada cuna con la tuerca, con la cabeza adentro; la autofrenante retiene el rulemán R3ZZ", E_ROT, "Pablo", "", None, None, "")
row("Tornillería", "Arandela plana M8 y arandela de retención a presión Ø8", 1, "conj", "Perno del carro, del otro lado de la ranura", E_ROT, "Pablo", "", None, None, "")
row("Tornillería", "Autoperforante 4,2 x 13", 14, "u", "Chapa del ventilador: 3 por pestaña (6); deflector: 1 por pestaña, 3 por lado (6); bandeja nacedora, lateral con fondo (2)", E_AIRE, "planos v3 / INTI 11-00", "", None, None, "Agujeros Ø4,5 en las pestañas; pre-agujero Ø3 en el lateral")
row("Tornillería", "Autoperforante 4,2 x 19", 6, "u", "Soportes de la nacedora: 3 por soporte, por los agujeros Ø4,5 del L de 3,2", E_CAL, "planos v3", "", None, None, "[S]: con 4,2 x 13 quedarían menos de 10 mm en el MDF")
row("Tornillería", "Tornillo M4 x 16 con tuerca y arandela", 4, "conj", "Ventilador a su chapa", E_AIRE, "propuesta", "", None, None, "[S]: largo según el marco del ventilador")
row("Tornillería", "Tornillo M4 x 10, tuerca y arandela dentada", 2, "conj", "Terminales de tierra a la budinera y a la contraplaca", E_CAL, "propuesta", "", None, None, "[S]: agujero Ø4,5, marcar en obra")
row("Tornillería", "Tornillo autorroscante 3,5 x 13 cabeza tanque", 8, "u", "Dentro de la caja del tablero: riel DIN (2), cablecanal (2), gabinete de la placa Olivia (4)", E_ELEC, "propuesta", "", None, None, "[S]: según la caja y el gabinete")
row("Tornillería", "Precinto plástico 3,6 x 150", 20, "u", "Cables de la cámara y del cajón", E_PM, "propuesta", "", None, None, "Cantidad [S]")


# Precios de tiendas web (no ML), consultados el 12/11/2026 con buscador.
# ítem: (enlace, precio de compra, unidades x compra, nota)
PLACA_MDF = (4.758, "https://laviruta.com/product/FAPLACBGH260", 147314.90)  # m², placa Egger blanco 18 mm 1830 x 2600
def mdf(area):
    m2, link, price = PLACA_MDF
    return (link, price, round(m2 / area, 3), "Precio de placa entera 1830 x 2600 prorrateado por área, sin desperdicio")

USD = 1510  # cotización usada en la hoja 'Horas Lib'
WEB = {
    "Lateral": mdf(1.104 * 0.5),
    "Tapa superior": mdf(0.5 * 0.518),
    "Tapa inferior": mdf(0.5 * 0.5),
    "Techo (divisor)": mdf(0.464 * 0.5),
    "Frente del cajón": mdf(0.464 * 0.112),
    "Fondo": mdf(0.5 * 1.122),
    "Puerta": mdf(0.5 * 1.01),
    "Pata de goma Ø40 x 20 con arandela": ("https://gpfmusic.com.ar/productos/set-x4-regaton-pata-de-goma-para-mueble-o-parlante-40x20mm/", 4164, 4, "Set x4, sin tornillos"),
    "Malla de bandeja": ("https://ferroscarp.com.ar/categoria-producto/hierros-de-construccion-y-mallas/mallas/mallas-soldadas-galvanizadas-en-rollo/", 13702, 4, "1 m de rollo; 4 piezas por metro [S]"),
    "Muñón del eje de bandeja": ("https://www.tubocenter.com.ar/product/barras-trafiladas-redondas-8mm-x-4mts/", 5294.24, 100, "Barra trefilada Ø8 x 4 m: unos 100 tramos de 40 mm por barra"),
    "Acople 8:8 motor - husillo": ("https://3dinsumos.com.ar/Producto/3DPrinter-AcopleAlu8-8", 7349.75, 1, ""),
    "Espiga 1/2\" rosca hembra": ("https://www.prodin.com.ar/productos/VE-2601/", 3479.96, 1, "Racord bronce rosca hembra BSP 1/2\""),
    "Cable TPR 3 x 2,5 mm²": ("https://www.electromedina.com.ar/presta17/cables/795-cable-taller-3x25-mm-x-mt-kalop.html", 3862.62, 1, "Precio por metro"),
    "Termocontraible 6,4 mm (rollo 10 m)": ("https://alef.com.ar/tienda/electricidad/terminales-cintas-y-aislaciones/termocontraible-6-4-mm-x-10-mtrs/", 7678, 1, ""),
    "Conector plug 2,1 x 5,5 macho a bornera": ("https://www.tanyx.com.ar/productos/ficha-macho-c-bornera-5-52-1-2-5/", 380, 1, ""),
    "Autoperforante 4,2 x 13": ("https://aluherrajes.com/producto/tornillo-punta-mecha-cabeza-tanque-42-x-13mm/", 18.24 * 500, 500, "Caja x500"),
    "Precinto plástico 3,6 x 150": ("https://urquinet.com.ar/productos/precinto-plastico-150-x-36mm-bolsa-100-unidades/", 2145, 100, "Bolsa x100"),
}
for i, item in enumerate(R):
    if isinstance(item, tuple) and item[1] in WEB:
        link, price, pack, extra = WEB.pop(item[1])
        nota = "; ".join(x for x in (item[10], extra, "Precio web (no ML) 12/11/2026") if x)
        R[i] = item[:7] + (link, price, pack, nota)
assert not WEB, WEB


# Hoja 'Tornillería v3': lista de compra de las fijaciones, con referencias al despiece.
SCREW_GROUPS = [
    ("Tornillos para madera", [
        "Tornillo para madera 4 x 40 (fondo)", "Tornillo para madera 4 x 25 (patas)",
        "Tornillo para madera 4 x 25 (bomba)", "Tornillo para madera 4 x 20 cabeza tanque",
        "Tornillo para madera 4 x 16 cabeza tanque", "Tornillo para madera 3,5 x 16",
        "Tornillo para madera 3,5 x 16 cabeza fresada (bisagras)", "Tornillo para madera 3 x 30",
        "Tornillo para madera 3 x 20"]),
    ("Autoperforantes y autorroscantes", [
        "Autoperforante 4,2 x 13", "Autoperforante 4,2 x 19", "Tornillo autorroscante 3,5 x 13 cabeza tanque",
        "Tornillo autorroscante 2,9 x 22"]),
    ("Tornillos métricos, tuercas y arandelas", [
        "Tornillo M3 x 12 con tuerca", "Tornillo Allen M4 x 25, tuerca M4 y tuerca autofrenante M4",
        "Tornillo M4 x 16 con tuerca y arandela", "Tornillo M4 x 10, tuerca y arandela dentada", "Arandela plana M3",
        "Arandela M8 perforada (Ø interior 8,5)", "Arandela plana M8 y arandela de retención a presión Ø8"]),
    ("Remaches, tarugos y otros", [
        "Remache pop aluminio 3,2 x 8", "Tarugo 8 x 40 mm", "Separador plástico 5 mm", "Precinto plástico 3,6 x 150"]),
]


def build(SRC, DST):
    wb = openpyxl.load_workbook(SRC)
    if "Despiece v3" in wb.sheetnames:
        del wb["Despiece v3"]
    ws = wb.create_sheet("Despiece v3", 0)
    head = ["módulo", "ítem", "cant x incu", "unidad", "material / medida de corte", "etapa de fabricación",
            "origen", "enlace", "precio de compra", "unidades x compra", "precio unitario",
            "precio x incubadora", "precio", "notas"]
    ws.append(head)
    bold = Font(bold=True)
    for c in ws[1]:
        c.font = bold
        c.fill = PatternFill("solid", fgColor="DDDDDD")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"

    first = 2
    rowof = {}
    for item in R:
        r = ws.max_row + 1
        if isinstance(item, str):
            ws.cell(r, 1, item).font = Font(bold=True, size=12)
            continue
        mod, it, cant, uni, mat, etapa, origen, link, precio, pack, nota = item
        rowof[it] = r
        vals = [mod, it, cant, uni, mat, etapa, origen, link, precio, pack]
        for col, v in enumerate(vals, 1):
            if v not in (None, ""):
                ws.cell(r, col, v)
        ws.cell(r, 11, '=IF(I{0}="","",I{0}/IF(J{0}="",1,J{0}))'.format(r))
        ws.cell(r, 12, '=IF(OR(K{0}="",C{0}=""),"",K{0}*C{0})'.format(r))
        ws.cell(r, 13, '=IF(C{0}="","SIN CANTIDAD",IF(I{0}="","SIN PRECIO","ok"))'.format(r))
        if nota:
            ws.cell(r, 14, nota)
    last = ws.max_row

    t = last + 2
    ws.cell(t, 2, "Total con precio, por incubadora").font = bold
    ws.cell(t, 12, "=SUM(L{}:L{})".format(first, last)).font = bold
    ws.cell(t + 1, 2, "Filas sin precio")
    ws.cell(t + 1, 12, '=COUNTIF(M{}:M{},"SIN PRECIO")'.format(first, last))
    ws.cell(t + 2, 2, "Filas sin cantidad")
    ws.cell(t + 2, 12, '=COUNTIF(M{}:M{},"SIN CANTIDAD")'.format(first, last))
    ws.cell(t + 3, 2, "Total para 2 incubadoras (solo con precio)")
    ws.cell(t + 3, 12, "=2*L{}".format(t))

    money = '#,##0'
    for r in range(first, t + 4):
        for col in (9, 11, 12):
            ws.cell(r, col).number_format = money
        for col in range(1, 15):
            ws.cell(r, col).alignment = Alignment(wrap_text=col in (2, 5, 14), vertical="top")

    rng = "A{}:N{}".format(first, last)
    ws.conditional_formatting.add(rng, FormulaRule(formula=['$M{}="SIN PRECIO"'.format(first)],
                                                  fill=PatternFill("solid", fgColor="FFE8A8")))
    ws.conditional_formatting.add(rng, FormulaRule(formula=['$M{}="SIN CANTIDAD"'.format(first)],
                                                  fill=PatternFill("solid", fgColor="F8C8C8")))

    for col, w in zip("ABCDEFGHIJKLMN", (12, 38, 9, 7, 48, 20, 16, 30, 12, 9, 11, 12, 13, 50)):
        ws.column_dimensions[col].width = w
    ws.auto_filter.ref = "A1:N{}".format(last)

    # Tornillería
    if "Tornillería v3" in wb.sheetnames:
        del wb["Tornillería v3"]
    tw = wb.create_sheet("Tornillería v3", 1)
    tw["A1"] = "Incubadoras a armar"
    tw["A1"].font = bold
    tw["B1"] = 2
    tw["B1"].font = Font(bold=True, color="0000FF")
    tw["C1"] = "Valor a cambiar: calcula la columna Total"
    for col, h in enumerate(["Ítem", "Cant. x incu", "Unidad", "Uso", "Etapa", "Total", "Notas"], 1):
        c = tw.cell(3, col, h)
        c.font = bold
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    r = 4
    for group, names in SCREW_GROUPS:
        tw.cell(r, 1, group).font = Font(bold=True, size=12)
        r += 1
        for name in names:
            s = rowof[name]
            tw.cell(r, 1, "=T('Despiece v3'!B%d)" % s)
            tw.cell(r, 2, "='Despiece v3'!C%d" % s)
            tw.cell(r, 3, "=T('Despiece v3'!D%d)" % s)
            tw.cell(r, 4, "=T('Despiece v3'!E%d)" % s)
            tw.cell(r, 5, "=T('Despiece v3'!F%d)" % s)
            tw.cell(r, 6, "=B%d*$B$1" % r)
            tw.cell(r, 7, "=T('Despiece v3'!N%d)" % s)
            for col in range(1, 8):
                tw.cell(r, col).alignment = Alignment(wrap_text=col in (1, 4, 7), vertical="top")
            r += 1
    for col, w in zip("ABCDEFG", (40, 10, 7, 60, 20, 9, 40)):
        tw.column_dimensions[col].width = w
    tw.freeze_panes = "A4"

    # Notas
    if "Notas v3" in wb.sheetnames:
        del wb["Notas v3"]
    n = wb.create_sheet("Notas v3", 2)
    notes = [
        ("Referencias", ""),
        ("V1", "Hoja 'Despiece V1' de este archivo: precios y enlaces."),
        ("COMPRAS", "Hoja 'Compras' de este archivo."),
        ("COMPRAS 24 11", "Hoja 'Compras 24 11' de la planilla LibreIncu nuevo en Google (24/11/2026)."),
        ("CAD", "Rediseno/LibreIncu_Rediseno_Despiece.py y fuente_calor.py (salida: LibreIncu_Rediseno_Despiece.FCStd)."),
        ("INTI", "Planos ALT-INC001 (OT 216-7256), Proyecto-Incubadora/HardWare/Mecanica."),
        ("MUEBLE", "Mueble con cajón superior (mueble-cortes.pdf, 25/11/2026)."),
        ("planos v3", "Planos LI150-V3 en Rediseno/planos/."),
        ("propuesta", "Fijación propuesta en la revisión de tornillería del 30/11/2026; no está en los planos ni en el CAD."),
        ("COSTOS", "Planilla 'Despiece y costos reales' en Google: compras y decisiones de taller del 11 al 15/12/2026."),
        ("taller", "Notas de taller durante la fabricación (11 al 15/12/2026)."),
        ("[S]", "Supuesto: medir o confirmar antes de comprar o cortar."),
        ("", ""),
        ("Uso", ""),
        ("Colores", "Amarillo: falta precio. Rojo: falta cantidad."),
        ("Precio", "precio unitario = precio de compra / unidades x compra; precio x incubadora = unitario x cantidad."),
        ("Packs", "El pack se elige al comprar; ajustar 'unidades x compra' y 'precio de compra' con lo que se compre."),
    ]
    for a, b in notes:
        n.append([a, b])
        if b == "" and a:
            n.cell(n.max_row, 1).font = bold
    n.column_dimensions["A"].width = 26
    n.column_dimensions["B"].width = 120
    wb.save(DST)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
