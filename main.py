import sys
import pygame

from config import LARGURA, ALTURA, FPS, COR_INTRO, COR_DERROTA, COR_VITORIA, AMARELO_DESTAQUE, BRANCO, CINZA_CLARO
from jogador import Jogador
from inimigo import Inimigo
from lutadores import LUTADORES
from sprites import desenhar_luta, texto, obter_sprite_lutador
from audio import audio


def desenhar_balao_fala(tela, fontes, fala, autor, pos_y=380):
    """Renderiza um balão estilizado com a fala cômica do lutador."""
    cx = LARGURA // 2
    largura_caixa = 680
    altura_caixa = 80
    rect_caixa = pygame.Rect(cx - largura_caixa // 2, pos_y, largura_caixa, altura_caixa)

    pygame.draw.rect(tela, (30, 30, 45), rect_caixa, border_radius=8)
    pygame.draw.rect(tela, AMARELO_DESTAQUE, rect_caixa, 2, border_radius=8)

    texto(tela, fontes["pequena"], f"{autor}:", (cx, pos_y + 20), AMARELO_DESTAQUE)
    texto(tela, fontes["pequena"], f'"{fala}"', (cx, pos_y + 50), BRANCO)


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Punch-Out dos Comediantes")
    relogio = pygame.time.Clock()
    fontes = {
        "grande": pygame.font.Font(None, 80),
        "media": pygame.font.Font(None, 38),
        "pequena": pygame.font.Font(None, 24),
    }

    indice = 0
    jogador = Jogador()
    inimigo = Inimigo(LUTADORES[indice])
    estado = "intro"
    pausado = False
    timer_intro = 2.8
    timer_vitoria = 3.0
    tempo_jogo = 0.0

    while True:
        dt = relogio.tick(FPS) / 1000.0

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                # Tecla M para silenciar
                if evento.key == pygame.K_m:
                    audio.alternar_mudo()

                # Tecla P para pausar durante a luta
                if evento.key == pygame.K_p and estado == "luta":
                    pausado = not pausado

                if not pausado:
                    if estado == "luta":
                        if evento.key in (pygame.K_SPACE, pygame.K_j):
                            jogador.socar(inimigo)
                        elif evento.key in (pygame.K_w, pygame.K_UP):
                            jogador.pular()
                        elif evento.key in (pygame.K_s, pygame.K_DOWN):
                            jogador.abaixar()

                    if estado == "intro" and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        timer_intro = 0.0

                    if estado == "vitoria_round" and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        timer_vitoria = 0.0

                    if estado in ("derrota", "fim") and evento.key == pygame.K_r:
                        indice = 0
                        jogador = Jogador()
                        inimigo = Inimigo(LUTADORES[indice])
                        estado = "intro"
                        timer_intro = 2.8
                        pausado = False

        if pausado:
            texto(tela, fontes["grande"], "PAUSA", (LARGURA // 2, ALTURA // 2 - 30), AMARELO_DESTAQUE)
            texto(tela, fontes["pequena"], "Pressione P para continuar", (LARGURA // 2, ALTURA // 2 + 30), BRANCO)
            pygame.display.flip()
            continue

        tempo_jogo += dt

        teclas = pygame.key.get_pressed()
        esquerda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
        direita = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
        jogador.posicao = -1 if esquerda and not direita else 1 if direita and not esquerda else 0

        cx = LARGURA // 2

        if estado == "intro":
            timer_intro -= dt
            tela.fill(COR_INTRO)

            # Exibe sprite do adversário na apresentação
            spr_apres = obter_sprite_lutador(inimigo.dados["nome"], "espera")["normal"]
            tela.blit(spr_apres, spr_apres.get_rect(center=(cx, 160)))

            texto(tela, fontes["grande"], inimigo.dados["nome"], (cx, 270), inimigo.dados["cor"])
            texto(tela, fontes["media"], f"Inspirado em {inimigo.dados['inspirado_em']}", (cx, 320))
            texto(tela, fontes["pequena"], f"Luta {indice + 1} de {len(LUTADORES)}", (cx, 355), CINZA_CLARO)

            # Fala cômica de introdução
            desenhar_balao_fala(tela, fontes, inimigo.dados["frase_intro"], inimigo.dados["nome"], 400)
            texto(tela, fontes["pequena"], "Pressione ESPAÇO ou ENTER para lutar!", (cx, 520), CINZA_CLARO)

            if timer_intro <= 0:
                estado = "luta"

        elif estado == "luta":
            jogador.atualizar(dt)
            inimigo.atualizar(dt, jogador)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo)

            if jogador.vida <= 0:
                estado = "derrota"
            elif inimigo.vida <= 0:
                # Oponente nocauteado! Avança para transição de vitória do round
                estado = "vitoria_round"
                timer_vitoria = 3.2

        elif estado == "vitoria_round":
            timer_vitoria -= dt
            tela.fill((15, 25, 20))

            # Exibe sprite do adversário caído
            spr_derrota = obter_sprite_lutador(inimigo.dados["nome"], "queda")["normal"]
            tela.blit(spr_derrota, spr_derrota.get_rect(center=(cx, 180)))

            texto(tela, fontes["grande"], "VITÓRIA!", (cx, 270), (80, 240, 100))
            texto(tela, fontes["media"], f"{inimigo.dados['nome']} foi nocauteado!", (cx, 320))

            # Fala cômica de derrota
            desenhar_balao_fala(tela, fontes, inimigo.dados["frase_derrota"], inimigo.dados["nome"], 380)
            texto(tela, fontes["pequena"], "Pressione ESPAÇO para a próxima luta...", (cx, 500), CINZA_CLARO)

            if timer_vitoria <= 0:
                indice += 1
                if indice >= len(LUTADORES):
                    estado = "fim"
                else:
                    jogador.vida = min(100, jogador.vida + 35)  # Recupera parte da vida
                    inimigo = Inimigo(LUTADORES[indice])
                    estado = "intro"
                    timer_intro = 2.8

        elif estado == "derrota":
            tela.fill(COR_DERROTA)
            texto(tela, fontes["grande"], "NOCAUTE!", (cx, 260), (255, 80, 80))
            texto(tela, fontes["media"], "Você foi ao chão! Aperte R para recomeçar", (cx, 340))

        elif estado == "fim":
            tela.fill(COR_VITORIA)
            texto(tela, fontes["grande"], "CAMPEÃO SUPREMO!", (cx, 240), AMARELO_DESTAQUE)
            texto(tela, fontes["media"], "Você derrotou todos os comediantes e o Rei Whind!", (cx, 320))
            texto(tela, fontes["pequena"], "O cinturão de ouro do humor é seu! Pressione R para jogar de novo",
                  (cx, 380), CINZA_CLARO)

        pygame.display.flip()


if __name__ == "__main__":
    main()
