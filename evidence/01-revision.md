Lee requirements.md e implementation-plan.md. No escribas ni modifiques código todavía.
Dime qué ambigüedades, contradicciones o problemas ves.

He revisado requirements.md y implementation-plan.md sin crear ni modificar código.     
  Estas son las contradicciones, ambigüedades y problemas que encuentro:                  
  ──────                                                                                  
  1. Contradicciones directas                                                             
                                                                                          
  1. Archivo de datos inexistente: ¿estado inicial válido o error (R9/A2 vs R12)?         
      • En requirements.md (R9) y A2, si el archivo de datos no existe todavía, list debe 
      imprimir No tasks. (código 0) y el archivo se crea solo al guardar la primera tarea 
      válida.                                                                             
      • Sin embargo, R12 dice literalmente: "If the data file or the file to import does  
      not exist, is not valid JSON or does not have the expected format, a clear error is 
      shown".                                                                             
      • Problema: Si data/tasks.json (o TODO_DATA_FILE) no existe aún y el usuario ejecuta
      list, edit 1, complete 1 o export, no queda claro si debe tratarse como lista vacía 
      (R9/A2) o como error con código 1 (R12).                                            
  2. Frontera entre códigos de salida 1 y 2 en validación de argumentos (argparse vs      
  validation.py)                                                                          
      • requirements.md (Sección 2) asigna código 1 a "invalid data" y código 2 a         
      "incorrect usage of the command line (handled by argparse, for example a missing    
      required option)".                                                                  
      • En Sección 5, valores como --priority urgent, --priority HIGH o complete abc /    
      complete 0 se clasifican como invalid inputs (y R2 exige un mensaje nombrando el    
      campo inválido).                                                                    
      • Problema: Si en argparse se usan choices=[...] (como sugiere --sort {id,priority, 
      due,status} en implementation-plan.md:20) o type=int para ID, argparse abortará con 
      código 2 y un mensaje genérico de uso en lugar de pasar por validation.py y salir   
      con 1. No está definido qué parámetros valida argparse (código 2) y cuáles          
      validation.py (código 1), especialmente en --priority, ID y los filtros de list (-- 
      status, --priority, --sort).                                                        
  3. export clasificado como mutación en el plan                                          
      • implementation-plan.md (Sección 4) incluye export dentro de las operaciones de    
      mutación ("isolating file writes to explicit mutations (add, edit, complete, import,
      export)"). export escribe un archivo externo, no muta el almacén de tareas.         
                                                                                          
  ──────                                                                                  
  2. Ambigüedades funcionales importantes                                                 
                                                                                          
  1. Orden de --sort status sin especificar                                               
      • R7 define el orden para priority (high, medium, low) y para due (fecha más cercana
      primero, sin fecha al final), pero no define el orden para status.                  
      • ¿Debe ir pending antes que completed (orden lógico de pendientes primero) o       
      completed antes que pending (orden alfabético 'c' < 'p')?                           
  2. Esquema JSON exacto del almacén vs exportación/importación                           
      • Sección 7 y implementation-plan.md:7 indican que el archivo principal guarda      
      next_id y la lista de tareas (un objeto JSON), mientras que export/import usan una  
      lista JSON [...] (R10, Sección 5).                                                  
      • Sin embargo, no se fijan los nombres exactos de las claves del almacén (por       
      ejemplo next_id y tasks vs otras) ni si en import los campos opcionales (description,
      priority, due_date, status) pueden omitirse o ser null, si status: "completed" se   
      conserva al importar (necesario para A9, aunque Sección 3 diga "A new task is       
      pending"), si title se recorta (strip) también al importar, o qué ocurre con campos 
      extra desconocidos o tipos incorrectos (p. ej. title: 123).                         
  3. Casos límite de edit y add                                                           
      • --due none: R3 introduce --due none solo en edit. No aclara si none es sensible a 
      mayúsculas (None/NONE) ni qué pasa si se usa en add --due none (debería fallar como 
      fecha inválida).                                                                    
      • edit ID sin flags opcionales: No se especifica si edit 1 sin --title/--           
      description/--priority/--due es un no-op válido (código 0) o un error.              
      • Precedencia de errores en edit: Si se ejecuta edit 99 --priority invalid,         
      ¿prevalece el error de ID inexistente (R8) o el de validación de datos (R2)?        
      • Formato de id inválido en edit/complete: En complete abc o complete 0, ¿debe      
      imprimirse un error de validación nombrando id (R2/Sección 5) o Error: task abc does
      not exist (R8)?                                                                     
  4. Comportamiento de list ante filtros vacíos, fechas nulas y errores                   
      • Si existen tareas pero los filtros (--status, --priority, --due-by) no devuelven  
      ninguna, ¿debe imprimirse No tasks. igual que cuando no hay tareas (R5)?            
      • No se indica cómo representar en la columna DUE una tarea sin fecha (p. ej., -,   
      vacío, none).                                                                       
      • No se especifica si filtros inválidos en list (como --due-by 2026-02-30 o --status
      unknown) salen con código 1 o 2.                                                    
  5. Comportamiento de import y flujos de salida (stdout / stderr)                        
      • Cuando R11 hace una importación parcial (código 0 según implementation-plan.md:22),
      no aclara si los avisos de registros rechazados van a stdout o stderr, ni cuál es el
      código de salida si el archivo tiene una lista válida [] o si todos los registros de
      la lista son inválidos (0 importados, N rechazados).                                
      • Tampoco se define si add imprime solo el número del id (ej. 1) o una frase, ni qué
      imprime edit o complete al completar por primera vez.                               
  6. Validación de integridad al cargar data/tasks.json (R12)                             
      • No está claro si R12 exige solo validar que el archivo sea un objeto JSON con     
      next_id y tasks bien tipados, o si también debe validar todas las reglas de Sección 
      3 para cada tarea guardada (incluyendo que next_id sea mayor que el máximo id       
      existente y no haya IDs duplicados).                                                
                                                                                          
  ──────                                                                                  
  3. Problemas menores / de forma en el plan y alcance                                    
                                                                                          
  • Marcadores de cita rotos en implementation-plan.md: Aparecen etiquetas literales como 
  [cite: 4], [cite: 1, 5] en casi todas las líneas del plan sin ninguna sección de        
  referencias que las explique.                                                           
  • Alcance de Docker en el Paso 5: implementation-plan.md (Paso 5) menciona "preparation 
  for packaging/verification in Docker", pero ni requirements.md ni el plan indican si hay
  que crear Dockerfile, pyproject.toml/requirements.txt, o si Docker es solo contexto de  
  diseño para TODO_DATA_FILE.                                                             
  • Casos borde de rutas (TODO_DATA_FILE y export PATH): No se aclara qué hacer si        
  TODO_DATA_FILE="" (¿usa data/tasks.json o da error?) ni si export PATH debe crear       
  directorios padre inexistentes o fallar con código 1.                                   
  ──────                                                                                  
  Si quieres, dime cómo prefieres resolver estos puntos (en especial R9 vs R12, códigos 1 
  vs 2, el orden de --sort status y el alcance de Docker) antes de pasar a implementar.   

![alt text](image.png)

El agente creó pyproject.toml, que no estaba en el plan. Sirve para que pytest encuentre el paquete.

Los tests se ejecutaron con Python 3.13, aunque se pide 3.12. Hay que volver a probar con 3.12 en Docker.


Antes del commit: ¿qué pasa si export recibe como PATH el propio archivo de datos? Compruébalo con un test. Si lo sobrescribe, haz que falle con StorageError sin modificar nada y añade ese test.

Tenías razón: al comprobarlo primero con el nuevo test                                                   
  (test_export_to_data_file_itself_raises_without_modifying_store), lo sobrescribía sin lanzar StorageError
  (reemplazando {"next_id": ..., "tasks": [...]} por una lista [...]).                                     
                                                                                                           
  Qué he cambiado                                                                                          
                                                                                                           
  • todo/storage.py:                                                                                       
      • Añadido _is_same_path (comparación resuelta con Path.resolve(), con fallback normalizado) para     
      detectar rutas equivalentes (relativas, con . o vía TODO_DATA_FILE).                                 
      • save_export (con data_file propagado desde export_tasks) ahora comprueba si export_path apunta al  
      archivo de datos y lanza StorageError (Cannot export to '...': cannot overwrite the data file) antes 
      de tocar nada.                                                                                       
  • tests/test_storage.py:                                                                                 
      • Añadido test_export_to_data_file_itself_raises_without_modifying_store, que verifica tanto ruta    
      explícita equivalente (tmp_path / "." / "tasks.json") como TODO_DATA_FILE, comprobando que lanza     
      StorageError y deja el almacén intacto.

Cambio de modelo a menos exigente por limite de creditos