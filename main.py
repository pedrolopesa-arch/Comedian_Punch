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


def desenhar_hud_audio(tela, fontes):
    """Exibe o status do som e volume no canto superior direito."""
    status_som = "MUDO (M)" if audio.mutado else f"SOM: {int(audio.volume * 100)}% (+/- | M)"
    cor = (255, 100, 100) if audio.mutado else (180, 220, 255)
    texto(tela, fontes["pequena"], status_som, (LARGURA - 110, 18), cor)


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
                # Controles de Áudio: M para silenciar, + e - para ajustar volume
                if evento.key == pygame.K_m:
                    audio.alternar_mudo()
                elif evento.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    audio.ajustar_volume(0.1)
                elif evento.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    audio.ajustar_volume(-0.1)

                # Tecla P para pausar durante a luta
                if evento.key == pygame.K_p and estado == "luta":
                    pausado = not pausado
                    if pausado:
                        audio.parar_musica()
                    else:
                        tipo_mus = "chefe" if "Whind" in inimigo.dados["nome"] else "normal"
                        audio.tocar_musica(tipo_mus)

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
                        audio.parar_musica()

        if pausado:
            texto(tela, fontes["grande"], "PAUSA", (LARGURA // 2, ALTURA // 2 - 30), AMARELO_DESTAQUE)
            texto(tela, fontes["pequena"], "Pressione P para continuar", (LARGURA // 2, ALTURA // 2 + 30), BRANCO)
            desenhar_hud_audio(tela, fontes)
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

            spr_apres = obter_sprite_lutador(inimigo.dados["nome"], "espera")["normal"]
            tela.blit(spr_apres, spr_apres.get_rect(center=(cx, 160)))

            texto(tela, fontes["grande"], inimigo.dados["nome"], (cx, 270), inimigo.dados["cor"])
            texto(tela, fontes["media"], f"Inspirado em {inimigo.dados['inspirado_em']}", (cx, 320))
            texto(tela, fontes["pequena"], f"Luta {indice + 1} de {len(LUTADORES)}", (cx, 355), CINZA_CLARO)

            desenhar_balao_fala(tela, fontes, inimigo.dados["frase_intro"], inimigo.dados["nome"], 400)
            texto(tela, fontes["pequena"], "Pressione ESPAÇO ou ENTER para lutar!", (cx, 520), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

            if timer_intro <= 0:
                estado = "luta"
                tipo_mus = "chefe" if "Whind" in inimigo.dados["nome"] else "normal"
                audio.tocar_musica(tipo_mus)

        elif estado == "luta":
            jogador.atualizar(dt)
            inimigo.atualizar(dt, jogador)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo)
            desenhar_hud_audio(tela, fontes)

            if jogador.vida <= 0:
                estado = "derrota"
                audio.parar_musica()
                audio.tocar_som("derrota")
            elif inimigo.vida <= 0:
                estado = "vitoria_round"
                timer_vitoria = 3.2
                audio.parar_musica()
                audio.tocar_som("nocaute")

        elif estado == "vitoria_round":
            timer_vitoria -= dt
            tela.fill((15, 25, 20))

            spr_derrota = obter_sprite_lutador(inimigo.dados["nome"], "queda")["normal"]
            tela.blit(spr_derrota, spr_derrota.get_rect(center=(cx, 180)))

            texto(tela, fontes["grande"], "VITÓRIA!", (cx, 270), (80, 240, 100))
            texto(tela, fontes["media"], f"{inimigo.dados['nome']} foi nocauteado!", (cx, 320))

            desenhar_balao_fala(tela, fontes, inimigo.dados["frase_derrota"], inimigo.dados["nome"], 380)
            texto(tela, fontes["pequena"], "Pressione ESPAÇO para a próxima luta...", (cx, 500), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

            if timer_vitoria <= 0:
                indice += 1
                if indice >= len(LUTADORES):
                    estado = "fim"
                    audio.tocar_som("vitoria")
                else:
                    jogador.vida = min(100, jogador.vida + 35)
                    inimigo = Inimigo(LUTADORES[indice])
                    estado = "intro"
                    timer_intro = 2.8

        elif estado == "derrota":
            tela.fill(COR_DERROTA)
            texto(tela, fontes["grande"], "NOCAUTE!", (cx, 260), (255, 80, 80))
            texto(tela, fontes["media"], "Você foi ao chão! Aperte R para recomeçar", (cx, 340))
            desenhar_hud_audio(tela, fontes)

        elif estado == "fim":
            tela.fill(COR_VITORIA)
            texto(tela, fontes["grande"], "CAMPEÃO SUPREMO!", (cx, 240), AMARELO_DESTAQUE)
            texto(tela, fontes["media"], "Você derrotou todos os comediantes e o Rei Whind!", (cx, 320))
            texto(tela, fontes["pequena"], "O cinturão de ouro do humor é seu! Pressione R para jogar de novo",
                  (cx, 380), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

        pygame.display.flip()


if __name__ == "__main__":
    main()
