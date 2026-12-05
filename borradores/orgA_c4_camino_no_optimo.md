# Cuestión 4 (alternativa): convergencia hacia el camino no óptimo

Borrador para revisar. No forma parte de la memoria. Donde pone [CAPTURA] va una salida de Packet Tracer que hay que sacar; donde pone [COMPLETAR], un dato que sale de esa captura.

## Enlaces desactivados

En la tabla de RA4 hay tres caminos de dos saltos hasta RA2: por RA1, por RA3 y por RA6. Para que RIP tenga que buscar otra solución se han desactivado con `shutdown` tres enlaces:

- el enlace entre RA4 y RA3 (Serial6/0 de RA4);
- el enlace entre RA4 y RA6 (Serial7/0 de RA4);
- el enlace entre RA1 y RA2 (Serial6/0 de RA1).

Al hacer `shutdown`, la consola indica que la interfaz pasa a `administratively down` y el protocolo de línea, a `down`.

[CAPTURA: shutdown de Serial6/0 y Serial7/0 en RA4]

[CAPTURA: shutdown de Serial6/0 en RA1]

Con estos tres enlaces caídos, el único camino entre RA4 y RA2 es RA4 → RA1 → RA3 → RA2, de tres saltos. Antes no aparecía en la tabla porque RIP solo guarda las rutas de menor métrica.

## Convergencia en RA4

1. Al caer sus enlaces con RA3 y RA6, RA4 elimina en el momento las rutas que pasaban por ellos. Hacia 172.81.50.192/30 (la red de RA2) le queda la ruta por RA1, con métrica 2.
2. Al caer el enlace RA1-RA2, RA1 pierde su ruta directa hacia RA2 y lo anuncia enseguida con una actualización disparada: 172.81.50.192/30 con métrica 16, es decir, inalcanzable. RA4 la recibe y deja de tener ruta válida hacia RA2.

[CAPTURA: debug ip rip en RA4, actualización de RA1 con 172.81.50.192/30 en 16 hops]

3. RA1 aprende después de RA3 que puede llegar a RA2 a través de él, con métrica 2, y se lo anuncia a RA4 con métrica 3.

[CAPTURA: debug ip rip en RA4, actualización de RA1 con 172.81.50.192/30 en 3 hops]

4. RA4 instala la nueva ruta: 172.81.50.192/30 con métrica 3 por RA1.

[CAPTURA: show ip route en RA4, línea 172.81.50.192/30 [120/3] via 172.81.50.165]

## Convergencia en RA2

1. Al caer el enlace con RA1, RA2 pierde las rutas que tenía por él. Por RA3 y RA6 tampoco le quedan caminos de dos saltos hacia RA4, porque esos routers ya no tienen enlace directo con RA4.
2. RA3 sigue llegando a RA4 a través de RA1 (dos saltos) y se lo anuncia a RA2. RA2 alcanza entonces las redes de RA4 por RA3, con un salto más que antes: por ejemplo, el enlace RA4-RA5 (172.81.50.160/30) con métrica 3 y la LAN A5 con métrica 4.

[CAPTURA: debug ip rip en RA2, actualizaciones recibidas de RA3]

[CAPTURA: show ip route en RA2, rutas hacia las redes de RA4 por 172.81.50.186]

## Resultado

La red converge a la única solución posible, RA4 → RA1 → RA3 → RA2 en los dos sentidos, con un salto más que los caminos óptimos. [COMPLETAR: tiempo aproximado que tarda, según el debug]

Al terminar, se vuelven a activar los tres enlaces con `no shutdown`.

## Capturas que hay que sacar en Packet Tracer

1. `debug ip rip` activo en RA4 y en RA2 antes de empezar.
2. En RA4: `interface Serial6/0`, `shutdown`; `interface Serial7/0`, `shutdown`. Capturar la consola.
3. En RA1: `interface Serial6/0`, `shutdown`. Capturar la consola.
4. Capturar el debug de RA4 y de RA2 mientras converge, hasta que dejen de cambiar las rutas.
5. `show ip route` en RA4 y en RA2 al final.
