import pygame
from pygame.locals import *
from sys import exit
from random import randint
from math import sin, cos, pi, hypot

pygame.init()
pygame.mixer.init()
som_derrota = pygame.mixer.Sound("derrota.mp3")


largura = 1920
altura = 1080
x = largura / 2
y = altura / 2

velocidade = 6  # velocidade

relogio = pygame.time.Clock()
esferas = []
tempo_ultima_esfera = 0
intervalo_esferas = 60

if vidas <= 0:
    game_over = True
    som_derrota.play()
tempo_invencivel = 0
duracao_invencivel = 60
pontos = 0

fonte = pygame.font.SysFont('arial', 60, True, True)
fonte_game_over = pygame.font.SysFont('arial', 120, True, True)
janela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("plateomintos(Taenia)🪱-Sobreviva no intestino!")

tempo_animacao = 0
velocidade_animacao = 0.1
amplitude_ondulacao = 6

def desenhar_minhoca_animada(surface, pos, tempo, invencivel=False):
    x, y = pos

    # Piscar quando invencível
    if invencivel and pygame.time.get_ticks() % 200 < 100:
        return

    cor_minhoca = (255, 150, 200)  # rosa
    cor_sombra = (230, 120, 170)

    segmentos = 10
    comprimento = 300

    for i in range(segmentos):
        offset = sin(tempo * 2 + i * 0.5) * amplitude_ondulacao
        seg_x = x + i * (comprimento // segmentos)
        seg_y = y + offset
        pygame.draw.circle(surface, cor_sombra, (seg_x + 3, seg_y + 3), 22)
        pygame.draw.circle(surface, cor_minhoca, (seg_x, seg_y), 22)

    # Cabeça maior
    pygame.draw.circle(surface, (255, 180, 220), (x, y), 28)
# -------------------------------
#     FUNÇÕES DAS ESFERAS
# -------------------------------

def spawnar_esfera():
    x_pos = randint(100, 1820)
    y_pos = randint(100, 980)
    tipo = "boa" if randint(1, 100) <= 70 else "maligna"
    esferas.append([x_pos, y_pos, tipo])

def desenhar_esfera(x_pos, y_pos, tipo):
    raio = 35

    if tipo == "boa":
        cor_esfera = (139, 69, 19)
        pygame.draw.circle(janela, cor_esfera, (x_pos, y_pos), raio)

    else:
        cor_esfera = (255, 255, 255)
        cor_aura = (150, 150, 150)

        for i in range(3):
            pygame.draw.circle(janela, cor_aura, (x_pos, y_pos), raio + 5 + i*2)

        pygame.draw.circle(janela, cor_esfera, (x_pos, y_pos), raio)

# -------------------------------
#     GAME OVER E RESET
# -------------------------------

def mostrar_tela_game_over():
    janela.fill((0, 0, 0))
    texto_game_over = fonte_game_over.render("GAME OVER", True, (255, 0, 0))
    rect_game_over = texto_game_over.get_rect(center=(largura/2, altura/2 - 100))
    janela.blit(texto_game_over, rect_game_over)
    motivo = fonte.render("A lombriga morreu por exesso de albendazol!", True, (255, 255, 255))
    rect_motivo = motivo.get_rect(center=(largura/2, altura/2))
    janela.blit(motivo, rect_motivo)
    pontos_final = fonte.render(f"Pontuação Final: {pontos}", True, (255, 215, 0))
    rect_pontos = pontos_final.get_rect(center=(largura/2, altura/2 + 100))
    janela.blit(pontos_final, rect_pontos)
    reiniciar = fonte.render("Pressione R para jogar novamente", True, (200, 200, 200))
    rect_reiniciar = reiniciar.get_rect(center=(largura/2, altura/2 + 200))
    janela.blit(reiniciar, rect_reiniciar)
    pygame.display.update()

def reiniciar_jogo():
    global x, y, pontos, vidas, game_over, tempo_invencivel, esferas
    x = largura / 2
    y = altura / 2
    pontos = 0
    vidas = 3
    game_over = False
    tempo_invencivel = 0
    esferas = []

spawnar_esfera()

while True:
    relogio.tick(60)
    janela.fill((80, 0, 0))

    for evento in pygame.event.get():
        if evento.type == QUIT:
            pygame.quit()
            exit()

        if game_over and evento.type == KEYDOWN and evento.key == K_r:
            reiniciar_jogo()

    if game_over:
        mostrar_tela_game_over()
        continue

    tempo_animacao += velocidade_animacao
    if tempo_invencivel > 0:
        tempo_invencivel -= 1

    # MOVIMENTO(CETAS DO TECLADO)
    teclas = pygame.key.get_pressed()
    if teclas[K_UP]:
        y -= velocidade
    if teclas[K_DOWN]:
        y += velocidade
    if teclas[K_LEFT]:
        x -= velocidade
    if teclas[K_RIGHT]:
        x += velocidade

    # Teletransporte das bordas
    if x < -300: x = largura
    elif x > largura: x = -300
    if y < -60: y = altura
    elif y > altura: y = -60

    # Spawn das esferas
    tempo_ultima_esfera += 1
    if tempo_ultima_esfera >= intervalo_esferas and len(esferas) < 10:
        spawnar_esfera()
        tempo_ultima_esfera = 0

    desenhar_minhoca_animada(janela, (x, y), tempo_animacao, tempo_invencivel > 0)
    centro_minhoca = (x, y)

    # Colisão esferas
    for esfera in esferas[:]:
        x_esf, y_esf, tipo = esfera
        desenhar_esfera(x_esf, y_esf, tipo)
        dist = hypot(centro_minhoca[0] - x_esf, centro_minhoca[1] - y_esf)

        if dist < 70:
            if tipo == "boa":
                pontos += 1
            else:
                if tempo_invencivel <= 0:
                    vidas -= 1
                    tempo_invencivel = duracao_invencivel
                    if vidas <= 0:
                        game_over = True

            esferas.remove(esfera)
            spawnar_esfera()

    janela.blit(fonte.render(f"Pontos: {pontos}", True, (255, 255, 255)), (largura/2 - 150, 30))
    janela.blit(fonte.render(f"Vidas: {vidas}", True, (255, 100, 100)), (50, 50))
    janela.blit(fonte.render(f"Bolas: {len(esferas)}", True, (200, 200, 200)), (largura - 250, 50))

    pygame.display.update()