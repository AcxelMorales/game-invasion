import pygame
import random
import math
from pygame import mixer

FUENTE_TEXTO = 'assets/font/Orbitron-Bold.ttf'

# Inicializar pygame
pygame.init()

# Reloj para controlar FPS
reloj = pygame.time.Clock()
FPS = 60  # Frames por segundo deseados

# Creamos la pantalla y definimos el loop infinito
pantalla = pygame.display.set_mode((800, 600))
se_ejecuta = True

# Configuraciones del juego
pygame.display.set_caption('Invasión Espacial')
pygame.display.set_icon(pygame.image.load('assets/img/ovni.png'))

# Musica
mixer.music.load('assets/music/MusicaFondo.mp3')
mixer.music.set_volume(.7)
mixer.music.play(-1)

# Jugador
img_jugador = pygame.image.load('assets/img/cohete.png')
jugador_x = 368
jugador_x_cambio = 0
jugador_y = 500

# enemigo
img_enemigo = []
enemigo_x = []
enemigo_y = []
enemigo_x_cambio = []
enemigo_y_cambio = []
cantidad_enemigos = 8

# Después de las variables de texto final
boton_salir_rect = None
juego_terminado = False

for _ in range(cantidad_enemigos):
    img_enemigo.append(pygame.image.load('assets/img/enemigo.png'))
    enemigo_x.append(random.randint(0, 736))
    enemigo_y.append(random.randint(50, 200))
    enemigo_x_cambio.append(2.5)
    enemigo_y_cambio.append(50)

# bala - Sistema de múltiples disparos
img_bala = pygame.image.load('assets/img/bala.png')
max_balas = 3
balas = []

# Sonidos
sonido_bala = mixer.Sound('assets/music/disparo.mp3')
sonido_colision = mixer.Sound('assets/music/Golpe.mp3')

# ============================================
# NUEVO: Sistema de niveles
# ============================================
nivel = 1
enemigos_por_nivel = 10  # Enemigos necesarios para subir de nivel
enemigos_eliminados_total = 0  # Contador total de enemigos eliminados
velocidad_base_enemigo = 2.5  # Velocidad inicial

# Puntaje
puntaje = 0
fuente = pygame.font.Font(FUENTE_TEXTO, 32)
fuente_nivel = pygame.font.Font(FUENTE_TEXTO, 28)
texto_x = 10
texto_y = 10

# Texto final de juego
texto_final = pygame.font.Font(FUENTE_TEXTO, 40)

# ============================================
# NUEVA: Función para aumentar dificultad
# ============================================
def subir_nivel():
    global nivel, velocidad_base_enemigo, cantidad_enemigos
    nivel += 1

    # Aumentar velocidad de enemigos
    velocidad_base_enemigo += 1
    for e in range(cantidad_enemigos):
        if enemigo_x_cambio[e] > 0:
            enemigo_x_cambio[e] = velocidad_base_enemigo
        else:
            enemigo_x_cambio[e] = -velocidad_base_enemigo

    # Opcional: agregar más enemigos cada 3 niveles
    if nivel % 3 == 0 and cantidad_enemigos < 15:
        img_enemigo.append(pygame.image.load('assets/img/enemigo.png'))
        enemigo_x.append(random.randint(0, 736))
        enemigo_y.append(random.randint(50, 200))
        enemigo_x_cambio.append(velocidad_base_enemigo)
        enemigo_y_cambio.append(50)
        cantidad_enemigos += 1

# Funciones
def dibujar_boton_salir():
    global boton_salir_rect
    boton_ancho = 200
    boton_alto = 60
    boton_x = (800 - boton_ancho) // 2
    boton_y = 350

    boton_salir_rect = pygame.Rect(boton_x, boton_y, boton_ancho, boton_alto)

    # Cambiar color si el mouse está sobre el botón
    mouse_pos = pygame.mouse.get_pos()
    if boton_salir_rect.collidepoint(mouse_pos):
        color_boton = (200, 0, 0)  # Rojo más oscuro
    else:
        color_boton = (255, 0, 0)  # Rojo normal

    pygame.draw.rect(pantalla, color_boton, boton_salir_rect)
    pygame.draw.rect(pantalla, (255, 255, 255), boton_salir_rect, 3)

    fuente_boton = pygame.font.Font(FUENTE_TEXTO, 28)
    texto = fuente_boton.render('SALIR', True, (255, 255, 255))
    texto_rect = texto.get_rect(center=boton_salir_rect.center)
    pantalla.blit(texto, texto_rect)

def mostrar_puntaje(x, y) -> None:
    texto = fuente.render(f'Puntaje: {puntaje}', True, (255, 255, 255))
    pantalla.blit(texto, (x, y))

def mostrar_fps() -> None:
    fps_actual = int(reloj.get_fps())
    texto = fuente_nivel.render(f'FPS: {fps_actual}', True, (150, 150, 150))
    pantalla.blit(texto, (800 - texto.get_width() - 10, 10))

# ============================================
# NUEVA: Función para mostrar nivel
# ============================================
def mostrar_nivel(x, y) -> None:
    texto = fuente_nivel.render(f'Nivel: {nivel}', True, (255, 255, 0))
    pantalla.blit(texto, (x, y))

def mostrar_progreso_nivel(x, y) -> None:
    enemigos_en_nivel = enemigos_eliminados_total % enemigos_por_nivel
    texto = fuente_nivel.render(f'{enemigos_en_nivel}/{enemigos_por_nivel}', True, (200, 200, 200))
    pantalla.blit(texto, (x, y))

def jugador(x, y) -> None:
    pantalla.blit(img_jugador, (x, y))

def enemigo(x, y, e) -> None:
    pantalla.blit(img_enemigo[e], (x, y))

def disparar_bala(x, y) -> bool:
    if len(balas) < max_balas:
        nueva_bala = {
            'x': x,
            'y': y,
            'velocidad': 10
        }
        balas.append(nueva_bala)
        sonido_bala.play()
        return True
    return False

def mover_balas() -> None:
    balas_a_eliminar = []
    for i, bala in enumerate(balas):
        bala['y'] -= bala['velocidad']
        if bala['y'] <= -64:
            balas_a_eliminar.append(i)
    for i in reversed(balas_a_eliminar):
        balas.pop(i)

def dibujar_balas() -> None:
    for bala in balas:
        pantalla.blit(img_bala, (bala['x'] + 16, bala['y'] + 10))

def detectar_colision(x_1, y_1, x_2, y_2) -> bool:
    distancia = math.sqrt(math.pow(x_1 - x_2, 2) + math.pow(y_1 - y_2, 2))
    return distancia < 27

def texto_final_ex() -> None:
    global juego_terminado
    juego_terminado = True
    fuente = texto_final.render('JUEGO TERMINADO', True, (255, 255, 255))
    pantalla.blit(fuente, (200, 200))
    dibujar_boton_salir()

# Loop del juego
while se_ejecuta:
    # Fondo
    pantalla.blit(pygame.image.load('assets/img/Fondo.jpg'), (0, 0))

    # Eventos
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            se_ejecuta = False
        if evento.type == pygame.MOUSEBUTTONDOWN and juego_terminado:
            if boton_salir_rect and boton_salir_rect.collidepoint(evento.pos):
                se_ejecuta = False
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_LEFT:
                jugador_x_cambio = -5
            if evento.key == pygame.K_RIGHT:
                jugador_x_cambio = 5
            if evento.key == pygame.K_SPACE:
                disparar_bala(jugador_x, jugador_y)
        if evento.type == pygame.KEYUP:
            if evento.key == pygame.K_LEFT or evento.key == pygame.K_RIGHT:
                jugador_x_cambio = 0

    # Movimientos del jugador
    jugador_x += jugador_x_cambio

    # Limitar bordes al jugador
    if jugador_x <= 0:
        jugador_x = 0
    elif jugador_x >= 736:
        jugador_x = 736

    # Movimientos del enemigo
    for e in range(cantidad_enemigos):
        # fin del juego
        if enemigo_y[e] > 500:
            for k in range(cantidad_enemigos):
                enemigo_y[k] = 1000
            texto_final_ex()
            break

        enemigo_x[e] += enemigo_x_cambio[e]

        # Limitar bordes al enemigo
        if enemigo_x[e] <= 0:
            enemigo_x_cambio[e] = velocidad_base_enemigo
            enemigo_y[e] += enemigo_y_cambio[e]
        elif enemigo_x[e] >= 736:
            enemigo_x_cambio[e] = -velocidad_base_enemigo
            enemigo_y[e] += enemigo_y_cambio[e]

        # Verificar colisión con cada bala activa
        balas_a_eliminar = []
        for i, bala in enumerate(balas):
            colision = detectar_colision(enemigo_x[e], enemigo_y[e], bala['x'], bala['y'])
            if colision:
                sonido_colision.play()
                balas_a_eliminar.append(i)
                puntaje += 1

                # ============================================
                # NUEVO: Sistema de niveles
                # ============================================
                enemigos_eliminados_total += 1

                # Verificar si debe subir de nivel
                if enemigos_eliminados_total % enemigos_por_nivel == 0:
                    subir_nivel()
                # ============================================

                enemigo_x[e] = random.randint(0, 736)
                enemigo_y[e] = random.randint(50, 200)
                break

        # Eliminar balas que colisionaron
        for i in reversed(balas_a_eliminar):
            balas.pop(i)

        enemigo(enemigo_x[e], enemigo_y[e], e)

    # Mover y dibujar balas
    mover_balas()
    dibujar_balas()

    # Mostrar información en pantalla
    mostrar_fps()
    mostrar_puntaje(texto_x, texto_y)
    mostrar_nivel(texto_x, texto_y + 40)  # Mostrar nivel debajo del puntaje
    mostrar_progreso_nivel(texto_x, texto_y + 75)  # Mostrar progreso
    jugador(jugador_x, jugador_y)

    # Actualizacion
    pygame.display.update()
    reloj.tick(FPS)  # AGREGAR ESTA LÍNEA

    # Actualizacion
    pygame.display.update()

pygame.quit()
