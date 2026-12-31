# Hon

[English demo and evaluation](EVALUATION.md)

## Hon 2.0 en el navegador

[Ver el video para AI in Finance](https://raw.githubusercontent.com/EliaquimTek/Hon/main/competition/Hon-demo.mp4) · [Subtítulos en inglés](competition/Hon.en.srt)

En PowerShell, desde esta carpeta, instala las dependencias y ejecuta el servidor local. Si ya tienes el entorno preparado, basta la última línea.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python app.py
```

Abre [Hon en español](http://127.0.0.1:8765/) o [Hon en inglés](http://127.0.0.1:8765/?lang=en). Para apagarlo presiona Ctrl+C en esa terminal. El servidor escucha solo en tu equipo.

1. Expande una diferencia para ver las filas originales. El gráfico usa los cierres disponibles para ambas carteras. Los puntos intermedios no cambian el cálculo final.
2. En **Nueva auditoría** prueba la comisión de un dólar o dos registros idénticos. Los ejemplos usan datos ficticios y funcionan sin clave.
3. Elige **Comparar mis archivos** para cargar dos registros y los precios en JSON. Puedes descargar las plantillas desde el formulario. El límite combinado es 8 MB, 2000 movimientos y 3000 fechas de cierre. Usa solo archivos locales de confianza.
4. Para PDF configura la clave antes de iniciar el servidor y autoriza el envío de texto a NVIDIA en el formulario. Las cargas se procesan en una carpeta temporal. La web no guarda rechazos en el registro de la terminal.
5. **Exportar PDF** abre la impresión del navegador. Elige guardar como PDF para conservar la vista actual con las filas que hayas desplegado.

### Investiga una diferencia

Pulsa **Brecha** para ver cuándo cambia la diferencia entre B y A, en puntos porcentuales. **Ambas** recupera las dos curvas. Escribe un símbolo en **Filtrar filas** para acotar la tabla sin modificar los totales. Despliega una fila para comparar sus importes y comisiones.

En **Mercado**, escribe el símbolo de una acción o fondo cotizado en bolsa (ETF) estadounidense, como NVDA, y pulsa **Consultar**. También puedes abrir la consulta desde el detalle de una diferencia. La aplicación local solicita a [Yahoo Finance](https://finance.yahoo.com/) los cierres en USD de un mes, tres meses o un año. No requiere cuenta. La demo estática ofrece un enlace al historial del símbolo.

El porcentaje compara el último cierre disponible con el primero del periodo. No incluye dividendos. Se omite el día actual en UTC. Los precios pueden reflejar desdoblamientos. Confirma fechas, moneda y ajustes con la fuente antes de usarlos. La conexión usa una ruta no oficial que puede cambiar o limitar consultas. El proveedor recibe el símbolo, el periodo y los datos habituales de conexión. No se envían tus archivos, saldos ni credenciales. La consulta no sustituye el archivo de precios de la auditoría.

Hon compara dos registros de la misma cartera y calcula cuánto cambia la rentabilidad al pasar de A a B. Funciona sin inteligencia artificial con CSV (tabla de texto separada por comas) y Excel. El lector opcional de PDF usa un LLM, un modelo de lenguaje que convierte texto en datos. Python valida y calcula los resultados.

## Prueba local en Windows

Abre PowerShell en la carpeta que contiene `main.py`. Usa Python 3.10 o posterior. Se probó con 3.14. El entorno virtual es una carpeta que mantiene las bibliotecas de Hon separadas de las de otros programas. Si ya tienes el entorno preparado, ve al segundo bloque.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
```

```powershell
.\.venv\Scripts\python -m unittest discover -v
.\.venv\Scripts\python main.py ejemplos/a.csv
.\.venv\Scripts\python main.py ejemplos/a.csv ejemplos/b.csv --mercado ejemplos/mercado.json
```

Las pruebas usan respuestas simuladas y no necesitan una clave. En el ejemplo A cobra 1 USD de comisión y B omite ese cargo. A rinde 2.810634 % y B 2.910714 %. La diferencia B menos A es +0.100080 puntos porcentuales. Si A es el registro correcto, B sobreestima el rendimiento. Hon no determina cuál fuente tiene razón.

## Usa tus registros

1. Guarda una copia de cada archivo en `data/inbox/`. Usa [a.csv](ejemplos/a.csv) como plantilla. Se lee la primera hoja de Excel. Usa fechas AAAA-MM-DD, decimales con punto y cifras positivas o cero. En CSV usa UTF-8, una codificación que conserva los acentos.
2. Conserva las columnas `fecha,instrumento,tipo,cantidad,precio,importe,moneda,comision`. En compra y venta el importe bruto es cantidad por precio. Si falta la columna comisión se toma cero. Registra el cargo una sola vez. Para un cargo independiente usa el tipo `comision` con el cargo en importe.
3. Para `deposito`, `retiro`, `comision` y `dividendo` usa cantidad cero y precio vacío. Indica el símbolo del dividendo. Para `split` (desdoblamiento de acciones) usa el factor en cantidad, por ejemplo 2 si cada acción pasa a ser dos, e importe cero. Respeta el orden de las operaciones del mismo día.
4. Copia [mercado.json](ejemplos/mercado.json) a `data/mercado.json`. JSON es texto organizado por nombres y valores. Indica las fechas inclusivas, una sola moneda y el mismo efectivo y posiciones iniciales para ambos registros. Si ya tienes acciones, incluye por ejemplo `"posicion_inicial":{"NVDA":"2"}, "apertura":{"NVDA":"100"}` para indicar unidades y precio unitario antes del primer movimiento.
5. En `cierres` pon precios unitarios al final del periodo y en cada fecha de depósito o retiro de cualquiera de los registros. Incluye todos los instrumentos con unidades en esos cortes. Usa precios coherentes con las unidades de cada fecha, sin duplicar el ajuste de un desdoblamiento. La auditoría usa los cierres del archivo y no convierte monedas.
6. Sustituye las rutas del ejemplo y ejecuta la comparación. Comprueba las filas señaladas con los originales. Los números de fila cuentan la cabecera como fila 1.

```powershell
.\.venv\Scripts\python main.py data/inbox/broker.csv data/inbox/registro.xlsx --mercado data/mercado.json
```

### Cómo se comprueba la diferencia

- R1 revisa cada movimiento y admite hasta 0.01 de diferencia en la multiplicación. Cuando hay saldo declarado en un PDF, R2 comprueba las unidades finales y R3 el efectivo final con tolerancia de 0.01. CSV y Excel solo pasan R1.
- Los movimientos rechazados se guardan localmente en `libro/cuarentena/cuarentena.jsonl`, un archivo con un registro por línea. Puede contener datos sensibles. Corrige los errores antes de comparar. Una extracción ilegible se detiene antes de esa validación.
- TWR significa rentabilidad ponderada por tiempo. Se supone que los depósitos y retiros ocurren al cierre. Para cada tramo se divide el valor final menos los depósitos más los retiros entre el valor inicial. Se multiplican los factores, se resta uno y se convierte a porcentaje. En A se obtiene `(1019/1000 × 1129/1119 − 1) × 100`. Cada tramo necesita capital inicial positivo. [Referencia metodológica de GIPS](https://www.gipsstandards.org/standards/gips-standards-for-firms/gips-standards-handbook-for-firms/).
- Hon sustituye los grupos de movimientos de A por los de B en orden de fecha y símbolo. Conserva duplicados. Cada impacto es el cambio de TWR tras esa sustitución. Si hay varias diferencias, el reparto puede depender del orden. El total es B menos A. Un cambio de fecha o símbolo aparece en dos grupos. Las cifras se muestran redondeadas.

## Conectar un LLM paso a paso

1. Ejecuta primero la prueba local. El adaptador incluido usa NVIDIA Nemotron 3.5 Lightning por defecto. Una API es el servicio que permite que Hon envíe texto al modelo y reciba la respuesta. **Con `--nvidia` se envía el texto completo de cada PDF a NVIDIA.** Comprueba permisos, privacidad y posibles cargos antes de usar datos reales. El PDF debe tener texto seleccionable en todas sus páginas.
2. Abre [NVIDIA Build](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b), inicia sesión, revisa las condiciones del modelo y genera una clave con **Get API Key**. Esa clave da acceso a tu cuenta. No la pegues en el código, GitHub ni el chat. [Referencia del servicio](https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-super-120b-a12b-infer).
3. En PowerShell, ejecuta esta línea y pega la clave cuando se solicite. Se guarda como variable de entorno, un valor que la terminal comparte con los programas que abre. La entrada queda oculta.

```powershell
$env:NVIDIA_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Clave de NVIDIA' -AsSecureString)).Password
```

4. Crea el PDF ficticio si aún no existe y compáralo contra B. El generador conserva el archivo si ya existe.

```powershell
.\.venv\Scripts\python ejemplos/crear_pdf.py
.\.venv\Scripts\python main.py data/inbox/hon_demo.pdf ejemplos/b.csv --mercado ejemplos/mercado.json --nvidia
```

5. Verifica dos movimientos aceptados, cero rechazos, 899 USD de efectivo, dos acciones NVDA y el mismo resultado de A que en la prueba local. Contrasta cada página, fecha, importe y comisión con el documento. El modelo puede omitir o inventar movimientos incluso si los saldos cuadran. Si falla, usa el CSV revisado. Los errores 401 o 403 indican problemas de clave o permisos. Si aparece 410, revisa el [catálogo de modelos](https://integrate.api.nvidia.com/v1/models). Para quitar una selección antigua y volver al modelo predeterminado, ejecuta `Remove-Item Env:HON_MODEL -ErrorAction SilentlyContinue`. Si aparece 429 revisa la cuota o espera antes de repetir. Puedes cambiar de modelo de chat de NVIDIA asignando su identificador a `$env:HON_MODEL`.
6. Cuando termines, borra la clave de la sesión.

```powershell
Remove-Item Env:NVIDIA_API_KEY
```

Las pruebas automáticas verifican el lector de PDF y la comunicación con respuestas ficticias. La calidad de la extracción real depende del modelo y del formato del documento.
