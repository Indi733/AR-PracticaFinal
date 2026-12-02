%%
Borrador. Donde pone ![[CAPTURA ...]] hay que pegar la imagen real, y donde pone [COMPLETAR: ...] hay un dato que solo sale de la captura.
Hacer todo sobre una copia (practica_final_interconexion.pkt), nunca sobre practica_final.pkt.
Capturas a hacer:
- 5.1: show ip route de RA2 y RB1, show ip protocols de RB1
- 5.2: tracert HA5 -> HB6, show ip route de RA3
- 5.3: show ip route de RB3 y RB4
- 5.4: show ip route de RB5 y RB6, y de RB5 con el area 3 sin stub (copia del .pkt)
- 5.5: show ip ospf database y los LS Update de tipo 1, 2, 3 y 5 (modo simulacion, filtro OSPF)
%%
### INTERCONEXIÓN Y REDISTRIBUCIÓN DE RUTAS

1. Muestre las tablas de rutas de R A2 y R B1 y coméntelas en detalle.

	Las dos organizaciones se conectan por el enlace `172.81.50.192/30`, entre la Serial7/0 de RA2 (`172.81.50.193`) y la Serial6/0 de RB1 (`172.81.50.194`). RB1 es el único router que ejecuta los dos protocolos: OSPF hacia el interior de la organización B y RIP hacia RA2. En RIP usamos la versión 2 con `no auto-summary` porque la organización A tiene subredes de distinto tamaño y así las máscaras viajan en los mensajes y las redes no se resumen.

	Para que cada organización conozca las rutas de la otra hay que redistribuir en los dos sentidos, y cada sentido se configura en el protocolo de destino:
	- En `router rip`: `redistribute ospf 1 metric 1`. Las rutas de B entran en RIP con métrica 1. La métrica hay que ponerla porque RIP no tiene un valor por defecto para rutas redistribuidas y sin ella se consideran inalcanzables.
	- En `router ospf 1`: `redistribute rip metric 20 metric-type 2 subnets`. Las rutas de A entran en OSPF como externas de tipo 2 con coste 20. Sin `subnets` solo se redistribuirían las redes con su máscara clásica y se perderían las subredes de A.

	Tabla de RA2:

	![[CAPTURA show ip route RA2]]

	Las redes de A aparecen como `R` (RIP) o `C` (conectadas). Las redes de B (`173.81.16.0/26`, las de las áreas 2 y 3 y los enlaces `173.81.17.x`) también aparecen como `R`, todas con next hop `172.81.50.194` por la Serial7/0. RA2 no sabe que existe OSPF: RB1 se las ha anunciado por RIP como si fueran suyas. Todas tienen la misma métrica porque RB1 las ha metido con el mismo valor inicial, así que dentro de RIP todas las redes de B están "a la misma distancia" aunque en OSPF tengan costes muy distintos. [COMPLETAR: métrica que se ve en la tabla]

	Tabla de RB1:

	![[CAPTURA show ip route RB1]]

	Las redes de B llegan por OSPF (`O` y `O IA`) y las conectadas (`C`) son los tres enlaces de RB1. Las redes de A aparecen como `R` por la Serial6/0 con next hop `172.81.50.193` (RA2). Además RB1 las anuncia hacia dentro de B como externas, y por eso en RB2 y RB3 aparecen como `O E2`. Con `show ip protocols` se ve que RB1 tiene los dos procesos y que cada uno redistribuye al otro:

	![[CAPTURA show ip protocols RB1]]

	Los procesos de RIP y OSPF no comparten nada entre ellos: `redistribute` coge de la tabla de rutas las rutas que vienen de un protocolo y las mete en el otro. La tabla de rutas de RB1 es el único punto donde se juntan.

2. Realice un traceroute del H A5 al H B6. Explica y justifica el camino que se sigue. Indique cómo es posible que el R A3, que utiliza un protocolo de enrutamiento intra-dominio, puede obtener información de otro SA distinto que utiliza un protocolo de enrutamiento intra-dominio diferente.

	![[CAPTURA tracert HA5 a HB6]]

	El camino es HA5 - RA5 - RA4 - [COMPLETAR: router intermedio de A] - RA2 - RB1 - RB3 - RB6 - HB6. Lo explicamos por tramos:
	- Dentro de A (RIP): RA4 tiene tres caminos de dos saltos hasta RA2 (por RA1, RA3 y RA6, como vimos en la pregunta 1 de la organización A), así que RIP los considera equivalentes y el tráfico sale por el primero de la tabla.
	- Entre organizaciones: RA2 reenvía por la Serial7/0 hacia RB1 porque RB1 le ha anunciado por RIP la red de HB6.
	- Dentro de B (OSPF): RB1 llega a la LAN B6 por RB3 porque tiene un enlace directo con él (coste 64), y de RB3 a RB6 hay otro enlace directo (64) más 1 de la FastEthernet de RB6, 129 en total. Por RB2 sería más caro, porque solo llegar a RB3 ya cuesta 128.

	En la vuelta, RB6 está en el área 3, que es stub y por tanto no conoce las redes de A. Manda el tráfico por la ruta por defecto a RB3 (el ABR), que sí tiene la ruta `O E2` hacia A y lo envía a RB1 y de ahí a RA2.

	RA3 solo habla RIP y no se entera de que existe OSPF. Quien hace de traductor es RB1. RB1 aprende las rutas de B por OSPF y con `redistribute ospf 1 metric 1` las introduce en su proceso RIP, y desde ese momento se las anuncia a RA2 como si fueran redes suyas. RA2 las incorpora a su tabla y las manda a sus vecinos (RA1, RA3 y RA6) en sus actualizaciones normales de RIP, y así llegan a RA3. Para RA3 son rutas RIP normales y no puede saber que su origen está en OSPF.

	![[CAPTURA show ip route RA3]]

	[COMPLETAR: métrica con la que RA3 ve las redes de B] La traducción pierde información, porque el coste de OSPF no se puede expresar en saltos. Por eso RB1 usa una métrica fija para todas las rutas, y en el sentido contrario hace lo mismo con el coste fijo 20 en OSPF.

3. Tras la redistribución consulte las tablas de rutas de los routers del Área 2 para demostrar que se trata de una totally stub área. ¿Qué sucede con la tabla de rutas? ¿Por qué?

	![[CAPTURA show ip route RB4]]

	![[CAPTURA show ip route RB3]]

	El área 2 la forman RB3 (el ABR) y RB4. En la tabla de RB4 solo aparecen sus dos redes conectadas y una ruta por defecto `O*IA 0.0.0.0/0` hacia RB3. No hay ninguna otra ruta `O IA` ni ninguna `O E2` de las redes de A. La tabla de RB4 es la misma que antes de conectar las organizaciones, y eso es lo que buscamos: la redistribución no le afecta. RB3, en cambio, sí tiene las rutas `O E2` de A.

	Esto se debe a la configuración `area 2 stub no-summary` en el ABR (RB3) y `area 2 stub` en RB4. En un área stub el ABR no deja entrar los LSA de tipo 5, que son las rutas externas que genera RB1 al redistribuir, ni los de tipo 4, que sirven para localizar al ASBR. Con `no-summary` además bloquea los de tipo 3, que son las rutas de otras áreas, y en su lugar inyecta un único LSA de tipo 3 con la ruta por defecto. Por eso en la tabla solo queda lo local y el `0.0.0.0/0`.

	La conectividad no se pierde, porque el área solo tiene una salida, RB3. RB4 manda todo lo que no conoce por defecto a RB3, que tiene la tabla completa. Lo que ganamos es que RB4 tiene una tabla y una base de datos mínimas, y los cambios fuera del área (por ejemplo que A anuncie una red nueva) no le provocan ningún recálculo.

4. Consulte también las tablas de rutas de los routers del Área 3 y explique por qué se trata de un área stub. ¿Qué ocurriría en el caso de que no fuera stub? ¿Por qué?

	![[CAPTURA show ip route RB5]]

	![[CAPTURA show ip route RB6]]

	En RB5 y RB6 aparecen todas las rutas internas de B (las `O IA` de las áreas 0, 1 y 2 y las `O` del área 3) y una ruta por defecto `O*IA 0.0.0.0/0` hacia RB3, pero no hay ninguna ruta `O E2` de la organización A. Esa es la diferencia con el área 2: en una stub siguen las rutas `O IA` y en una totally stub no. Es stub y no totally stub porque en RB3 está `area 3 stub` sin `no-summary`. El ABR filtra los LSA de tipo 4 y 5 y, a cambio, inyecta la ruta por defecto. Todos los routers del área (RB3, RB5 y RB6) tienen que estar configurados como stub, porque el bit E de los Hello debe coincidir y, si uno no lo está, no forma adyacencia.

	Para ver qué pasaría si no fuera stub, quitamos `area 3 stub` en los tres routers (en una copia del .pkt):

	![[CAPTURA show ip route RB5 sin stub]]

	Ahora RB3 deja pasar al área los LSA de tipo 5 que genera RB1 y los de tipo 4 que describen cómo llegar a él. RB5 y RB6 tienen una ruta `O E2` por cada red de A, [COMPLETAR: número de rutas] más que antes, y desaparece la ruta por defecto. La conectividad sería la misma, pero con tablas y bases de datos más grandes, y cualquier cambio en A provocaría inundación de LSA y recálculo de SPF también en el área 3. Y no aporta nada, porque todo el tráfico hacia A sale por RB3 igualmente.

5. Utilizando la herramienta Cisco Packet Tracer capture tráfico OSPF para mostrar al menos cuatro tipos de LSAs diferentes que se intercambian los routers del escenario e indique su propósito.

	![[CAPTURA show ip ospf database]]

	Capturamos en modo simulación con el filtro de OSPF y miramos los paquetes LS Update, que son los que llevan los LSA completos. Los cuatro tipos que vemos son:

	- Tipo 1 (Router): lo genera cada router, uno por área. Lo vemos en el LS Update entre RB5 y RB6, en el área 3. Describe los enlaces del router y su coste, y es lo que usa el SPF para construir el grafo del área.

	![[CAPTURA LS Update tipo 1]]

	- Tipo 2 (Network): lo genera el DR de una red multiacceso. Lo vemos en la LAN entre RB3 y RB4, en el área 2, donde el DR es RB4 por su prioridad 100. Lista los routers conectados a esa red para que el SPF la trate como un nodo más.

	![[CAPTURA LS Update tipo 2]]

	- Tipo 3 (Summary): lo generan los ABR. Lo vemos en el LS Update de RB3 hacia el área 0, con los rangos `173.81.16.64/26`, `173.81.16.128/26` y `173.81.16.192/29`. Anuncia a un área las redes de otra área, una por red o por rango agregado, sin dar detalle de la topología.

	![[CAPTURA LS Update tipo 3]]

	- Tipo 5 (AS-external): lo genera el ASBR, que es RB1. Lo vemos en el LS Update de RB1 hacia RB2 y RB3, con las redes de A. Anuncia redes de fuera del sistema autónomo con su coste externo (20, tipo E2), y el router que las origina sigue siendo RB1.

	![[CAPTURA LS Update tipo 5]]

	El tipo 4 (ASBR summary) no se intercambia en este escenario. Lo genera un ABR para avisar de dónde está el ASBR a las áreas que no lo contienen. RB1 está en el área 0, así que los ABR tendrían que mandarlo a las áreas 1, 2 y 3. Pero el área 1 solo tiene la LAN B2, que es `passive-interface` y no envía OSPF, y las áreas 2 y 3 son stub, que filtran los tipos 4 y 5. Si se quiere ver, con el área 3 sin stub (el experimento de la pregunta 4) RB3 manda a RB5 y RB6 el tipo 4 con RB1 como ASBR:

	![[CAPTURA LS Update tipo 4]]
