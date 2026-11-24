import sys
import pygame

from config import LARGURA, ALTURA, FPS, COR_INTRO, COR_DERROTA, COR_VITORIA
from jogador import Jogador
from inimigo import Inimigo
from lutadores import LUTADORES
from sprites import desenhar_luta, texto
from audio import audio


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Punch-Out dos Comediantes")
    relogio = pygame.time.Clock()
    fontes = {
        "grande": pygame.font.Font(None, 90),
        "media": pygame.font.Font(None, 40),
        "pequena": pygame.font.Font(None, 24),
    }

    indice = 0
    jogador = Jogador()
    inimigo = Inimigo(LUTADORES[indice])
    estado = "intro"
    timer_intro = 2.0
    tempo_jogo = 0.0

    while True:
        dt = relogio.tick(FPS) / 1000.0
        tempo_jogo += dt

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if estado == "luta" and evento.key in (pygame.K_SPACE, pygame.K_j):
                    jogador.socar(inimigo)
                if estado in ("derrota", "fim") and evento.key == pygame.K_r:
                    indice = 0
                    jogador = Jogador()
                    inimigo = Inimigo(LUTADORES[indice])
                    estado, timer_intro = "intro", 2.0

        teclas = pygame.key.get_pressed()
        esquerda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
        direita = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
        jogador.posicao = -1 if esquerda and not direita else 1 if direita and not esquerda else 0

        if estado == "intro":
            timer_intro -= dt
            tela.fill(COR_INTRO)
            texto(tela, fontes["grande"], inimigo.dados["nome"], (LARGURA // 2, 250), inimigo.dados["cor"])
            texto(tela, fontes["media"], f"Inspirado em {inimigo.dados['inspirado_em']}", (LARGURA // 2, 330))
            texto(tela, fontes["pequena"], f"Luta {indice + 1} de {len(LUTADORES)}", (LARGURA // 2, 380))
            if timer_intro <= 0:
                estado = "luta"

        elif estado == "luta":
            jogador.atualizar(dt)
            inimigo.atualizar(dt, jogador)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo)
            if jogador.vida <= 0:
                estado = "derrota"
            elif inimigo.vida <= 0:
                indice += 1
                if indice >= len(LUTADORES):
                    estado = "fim"
                else:
                    jogador.vida = min(100, jogador.vida + 30)  # recupera um pouco entre lutas
                    inimigo = Inimigo(LUTADORES[indice])
                    estado, timer_intro = "intro", 2.0

        elif estado == "derrota":
            tela.fill(COR_DERROTA)
            texto(tela, fontes["grande"], "NOCAUTE!", (LARGURA // 2, 260), (255, 80, 80))
            texto(tela, fontes["media"], "Aperte R para recomeçar", (LARGURA // 2, 340))

        elif estado == "fim":
            tela.fill(COR_VITORIA)
            texto(tela, fontes["grande"], "CAMPEÃO!", (LARGURA // 2, 260), (255, 220, 0))
            texto(tela, fontes["media"], "Você venceu todos os comediantes. R para jogar de novo",
                  (LARGURA // 2, 340))

        pygame.display.flip()


if __name__ == "__main__":
    main()
