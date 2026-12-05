---
tipo: practica
asignatura: AR
numero: 7
temas:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
pdf:
---
### ORGANIZACIÓN A

1. Muestre las tablas de rutas del Router A4 (en la figura R A4. Por simplificar el enunciado, de aquí en adelante, usaremos “R”, en lugar de “Router”) y comente los aspectos más relevantes. **¿Cuál es el camino óptimo para alcanzar la interfaz de R A2 que conecta con la Organización B (P2P A-B)? ¿Por qué? ¿Cuántas alternativas hay para alcanzarlo según la tabla de rutas? ¿Cuáles son y por qué?**

	Viendo la topología desde RA4 hay 3 caminos para llegar a RA2 todos con el mismo numero de saltos. Al ejecutar `show ip route` en RA4 vemos que su tabla de rutas, se cogen los tres caminos. Al no haber ninguno que predomine sobre los demás se aceptan los 3.

	A continuación se muestra la tabla donde ser observan las 3 rutas.
	
	![[Pasted image 20261109163241.png]]

	Las 3 ultimas filas se puede observar que para llegar a `172.81.50.192` hay tres caminos posibles de 2 saltos cada uno `[120/2]` vía RA1, RA3 y RA6.


2. Utilizando información de las tablas de rutas y capturas del tráfico RIP en la red (PDUs de Cisco Packet Tracer y/o salida de debug de los routers Cisco), explique el funcionamiento de split horizon sobre algún enlace de la red.


	RA4
	![[Pasted image 20261109170058.png]]

	RA1 
	![[Pasted image 20261109170041.png]]


   En estas dos fotos podemos obesrevar el trafico de mensajes RIP entre el router A4 y el A1. En la primera imagen vemos como llega un mensaje anunciado el vector de distancias de A1 en el dice hasta donde sabe llegar y cuantos saltos hacen falta A4 lo apuntara y sumara un salto. A4 ya había compartido su información antes como se ve en la segunda imagen en ella había mandado que sabia llegar a la subred 172.81.50.0. Como vemos en el mensaje procedente de A1 esa información no se comparte demostrando asi el funcionamiento de split horizont. 

3. Empleando el comando tracert, muestre la ruta que sigue el tráfico desde el Host A5 (en la figura aparece como H A5, de aquí en adelante, por simplificar, en lugar de “Host” utilizaremos “H”) hasta la interfaz de R A2 que conecta con la Organización B (P2P A-B).

	![[Pasted image 20261109144057.png]]

	Podemos ver que el camino elegido es HA5-RA5-RA4-RA1-RA2. Si repetimos el tracert vemos que sigue eligiendo esa ruta. Eso se debe simplemente porque es el primer camino en la tabla de rutas de RA4 por lo tanto al no tener implementado ningún mecanismo de balanceo erigirá siempre que sea posible esa ruta.

4. Con la simulación en marcha, desactive en R A4 la interfaz de salida de la ruta óptima hacia R A2. Utilizando información de las tablas de rutas y capturas del tráfico RIP en la red (PDUs de Cisco Packet Tracer y/o salida de debug de los routers Cisco), explique en detalle cómo RIP converge a una nueva solución para alcanzar R A2. Céntrese únicamente en los routers R A4 y R A2.

5.  Indique, en caso de que aplique, el funcionamiento sobre este escenario y el uso de las técnicas triggered updates y poison revers

## 1. Caída de la interfaz activa (`Serial3/0` — Enlace P2P RA4-RA1 `172.81.50.164/30`)

El administrador desactiva la interfaz `Serial3/0`. El sistema operativo detecta la caída física y de protocolo de línea de forma inmediata.

```
RA4#debug ip rip
RIP protocol debugging is on
RA4#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
RA4(config)#interface Serial3/0
RA4(config-if)#shutdown
RA4(config-if)#
%LINK-5-CHANGED: Interface Serial3/0, changed state to administratively down

%LINEPROTO-5-UPDOWN: Line protocol on Interface Serial3/0, changed state to down
```

## 2. Recepción inicial de Triggered Updates y Poison Reverse tras el fallo

Al detectarse la caída del enlace `172.81.50.164/30`, los vecinos informan con métrica `16` (infinito) sobre la red caída y envían sus vectores de distancia actualizados hacia las redes de la topología:

```
RIP: received v2 update from 172.81.50.169 on Serial6/0
      172.81.50.164/30 via 0.0.0.0 in 16 hops
RIP: received v2 update from 172.81.50.174 on Serial7/0
      172.81.48.0/23 via 0.0.0.0 in 3 hops
      172.81.50.128/27 via 0.0.0.0 in 1 hops
      172.81.50.176/30 via 0.0.0.0 in 3 hops
      172.81.50.180/30 via 0.0.0.0 in 2 hops
      172.81.50.184/30 via 0.0.0.0 in 2 hops
      172.81.50.188/30 via 0.0.0.0 in 1 hops
      172.81.50.192/30 via 0.0.0.0 in 2 hops
```

## 3. Primera emisión de actualizaciones de RA4 (Fase transitoria)

RA4 recalcula sus rutas utilizando los caminos alternativos disponibles (`Serial6/0` y `Serial7/0`) y difunde su nuevo vector de distancias hacia la dirección multicast `224.0.0.9`, aplicando **Split Horizon** en cada interfaz de salida:

```
RIP: sending  v2 update to 224.0.0.9 via Serial7/0 (172.81.50.173)
RIP: build update entries
      172.81.50.0/25 via 0.0.0.0, metric 2, tag 0
      172.81.50.160/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.176/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 2, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial6/0 (172.81.50.170)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 4, tag 0
      172.81.50.0/25 via 0.0.0.0, metric 2, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.160/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.180/30 via 0.0.0.0, metric 3, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 2, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial2/0 (172.81.50.161)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 4, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.176/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.180/30 via 0.0.0.0, metric 3, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.192/30 via 0.0.0.0, metric 3, tag 0
```

## 4. Recepción de actualizaciones convergidas de los vecinos

RA4 recibe las actualizaciones completas de sus tres vecinos activos (`172.81.50.169` por `Serial6/0`, `172.81.50.162` por `Serial2/0` y `172.81.50.174` por `Serial7/0`), confirmando las nuevas métricas óptimas hacia todas las subredes (incluida la red `172.81.50.192/30` del enlace P2P A-B en 2 saltos y el envenenamiento `16 hops` para el enlace caído `172.81.50.164/30`):

```
RIP: received v2 update from 172.81.50.169 on Serial6/0
      172.81.48.0/23 via 0.0.0.0 in 2 hops
      172.81.50.164/30 via 0.0.0.0 in 16 hops
      172.81.50.176/30 via 0.0.0.0 in 1 hops
      172.81.50.180/30 via 0.0.0.0 in 2 hops
      172.81.50.184/30 via 0.0.0.0 in 1 hops
      172.81.50.188/30 via 0.0.0.0 in 2 hops
      172.81.50.192/30 via 0.0.0.0 in 2 hops
RIP: received v2 update from 172.81.50.162 on Serial2/0
      172.81.50.0/25 via 0.0.0.0 in 1 hops
RIP: received v2 update from 172.81.50.174 on Serial7/0
      172.81.48.0/23 via 0.0.0.0 in 3 hops
      172.81.50.128/27 via 0.0.0.0 in 1 hops
      172.81.50.180/30 via 0.0.0.0 in 2 hops
      172.81.50.184/30 via 0.0.0.0 in 2 hops
      172.81.50.188/30 via 0.0.0.0 in 1 hops
      172.81.50.192/30 via 0.0.0.0 in 2 hops
```

## 5. Estado final convergido emitido por RA4

Con la topología estabilizada, RA4 emite su vector de distancias definitivo (observando cómo la red `172.81.48.0/23` pasa a anunciarse con métrica `3` en lugar de `4`, y `172.81.50.192/30` mantiene métrica `3` hacia `Serial2/0`):

```
RIP: sending  v2 update to 224.0.0.9 via Serial7/0 (172.81.50.173)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 3, tag 0
      172.81.50.0/25 via 0.0.0.0, metric 2, tag 0
      172.81.50.160/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.176/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 2, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial6/0 (172.81.50.170)
RIP: build update entries
      172.81.50.0/25 via 0.0.0.0, metric 2, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.160/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 2, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial2/0 (172.81.50.161)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 3, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.176/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.180/30 via 0.0.0.0, metric 3, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.192/30 via 0.0.0.0, metric 3, tag 0
```

   # Registro de Transición y Convergencia RIP — Router RA2

## 1. Recepción de Triggered Updates con métrica 16 (Infinito) desde los vecinos

Inmediatamente tras la caída del enlace `172.81.50.164/30` (RA4-RA1), **RA2** recibe actualizaciones disparadas (_Triggered Updates_) por sus tres interfaces internas (`Serial6/0`, `Serial2/0` y `Serial3/0`). Inicialmente, RA1 (`172.81.50.181` en `Serial6/0`) marca como inalcanzables (`16 hops`) todas las subredes que alcanzaba a través de RA4, mientras que los vecinos por `Serial2/0` y `Serial3/0` notifican la caída del enlace `172.81.50.164/30` en `16 hops`:

```
RA2#debug ip rip
RIP protocol debugging is on
RA2#RIP: received v2 update from 172.81.50.181 on Serial6/0
      172.81.50.0/25 via 0.0.0.0 in 16 hops
      172.81.50.128/27 via 0.0.0.0 in 16 hops
      172.81.50.160/30 via 0.0.0.0 in 16 hops
      172.81.50.164/30 via 0.0.0.0 in 16 hops
      172.81.50.168/30 via 0.0.0.0 in 16 hops
      172.81.50.172/30 via 0.0.0.0 in 16 hops
RIP: received v2 update from 172.81.50.190 on Serial2/0
      172.81.50.164/30 via 0.0.0.0 in 16 hops
RIP: received v2 update from 172.81.50.186 on Serial3/0
      172.81.50.164/30 via 0.0.0.0 in 16 hops
```

## 2. Emisión de actualizaciones de RA2 (Poison Reverse + Nuevas rutas alternativas)

RA2 invalida el camino hacia RA4 a través de RA1 (`Serial6/0`) y recalcula sus rutas utilizando las vías alternativas (`Serial3/0` y `Serial2/0`), manteniendo las mismas métricas óptimas hacia RA4 (`metric 2` para `172.81.50.168/30` y `172.81.50.172/30`, y `metric 4` para la red `172.81.50.0/25`). Al mismo tiempo, propaga el envenenamiento (`metric 16`) de la red caída `172.81.50.164/30` por todas sus interfaces:

```
RIP: sending  v2 update to 224.0.0.9 via Serial7/0 (172.81.50.193)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 2, tag 0
      172.81.50.0/25 via 0.0.0.0, metric 4, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.160/30 via 0.0.0.0, metric 3, tag 0
      172.81.50.164/30 via 0.0.0.0, metric 16, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.176/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.180/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 1, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial3/0 (172.81.50.185)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 2, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.164/30 via 0.0.0.0, metric 16, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.180/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.192/30 via 0.0.0.0, metric 1, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial2/0 (172.81.50.189)
RIP: build update entries
      172.81.48.0/23 via 0.0.0.0, metric 2, tag 0
      172.81.50.164/30 via 0.0.0.0, metric 16, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.176/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.180/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.192/30 via 0.0.0.0, metric 1, tag 0
RIP: sending  v2 update to 224.0.0.9 via Serial6/0 (172.81.50.182)
RIP: build update entries
      172.81.50.0/25 via 0.0.0.0, metric 4, tag 0
      172.81.50.128/27 via 0.0.0.0, metric 2, tag 0
      172.81.50.160/30 via 0.0.0.0, metric 3, tag 0
      172.81.50.168/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.172/30 via 0.0.0.0, metric 2, tag 0
      172.81.50.184/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.188/30 via 0.0.0.0, metric 1, tag 0
      172.81.50.192/30 via 0.0.0.0, metric 1, tag 0
```

## 3. Recepción final de actualizaciones convergidas en RA2

Finalmente, todos los vecinos de RA2 (incluyendo RA1 por `Serial6/0`, que ya ha reconvergido a través de RA3/RA6) envían sus vectores de distancia estabilizados. RA1 vuelve a anunciar las subredes de RA4 y HA5 (`172.81.50.0/25` en `4 hops`, `172.81.50.160/30` en `3 hops`, `172.81.50.168/30` en `2 hops`), confirmando la convergencia completa de toda la Organización A:

```
RIP: received v2 update from 172.81.50.190 on Serial2/0
      172.81.50.0/25 via 0.0.0.0 in 3 hops
      172.81.50.128/27 via 0.0.0.0 in 1 hops
      172.81.50.160/30 via 0.0.0.0 in 2 hops
      172.81.50.164/30 via 0.0.0.0 in 16 hops
      172.81.50.168/30 via 0.0.0.0 in 2 hops
      172.81.50.172/30 via 0.0.0.0 in 1 hops
RIP: received v2 update from 172.81.50.186 on Serial3/0
      172.81.48.0/23 via 0.0.0.0 in 2 hops
      172.81.50.0/25 via 0.0.0.0 in 3 hops
      172.81.50.160/30 via 0.0.0.0 in 2 hops
      172.81.50.164/30 via 0.0.0.0 in 16 hops
      172.81.50.168/30 via 0.0.0.0 in 1 hops
      172.81.50.172/30 via 0.0.0.0 in 2 hops
      172.81.50.176/30 via 0.0.0.0 in 1 hops
RIP: received v2 update from 172.81.50.181 on Serial6/0
      172.81.48.0/23 via 0.0.0.0 in 1 hops
      172.81.50.0/25 via 0.0.0.0 in 4 hops
      172.81.50.160/30 via 0.0.0.0 in 3 hops
      172.81.50.168/30 via 0.0.0.0 in 2 hops
      172.81.50.176/30 via 0.0.0.0 in 1 hops
```