import sys
import pygame

from config import (
    LARGURA, ALTURA, FPS, COR_INTRO, COR_DERROTA, COR_VITORIA,
    AMARELO_DESTAQUE, BRANCO, CINZA_CLARO, CINZA_ESCURO, PRETO, VERDE_VIDA, VERMELHO_VIDA
)
from jogador import Jogador
from inimigo import Inimigo
from lutadores import LUTADORES
from sprites import desenhar_luta, texto, obter_sprite_lutador, obter_sprite_jogador
from audio import audio


def desenhar_balao_fala(tela, fontes, fala, autor, pos_y=380):
    """Renderiza um balão estilizado com a fala cômica do lutador."""
    cx = LARGURA // 2
    largura_caixa = 700
    altura_caixa = 85
    rect_caixa = pygame.Rect(cx - largura_caixa // 2, pos_y, largura_caixa, altura_caixa)

    pygame.draw.rect(tela, (30, 30, 48), rect_caixa, border_radius=10)
    pygame.draw.rect(tela, AMARELO_DESTAQUE, rect_caixa, 2, border_radius=10)

    texto(tela, fontes["pequena"], f"{autor}:", (cx, pos_y + 22), AMARELO_DESTAQUE)
    texto(tela, fontes["pequena"], f'"{fala}"', (cx, pos_y + 54), BRANCO)


def desenhar_hud_audio(tela, fontes):
    """Exibe o status do som e volume no canto superior direito."""
    status_som = "MUDO (M)" if audio.mutado else f"SOM: {int(audio.volume * 100)}% (+/- | M)"
    cor = (255, 100, 100) if audio.mutado else (180, 220, 255)
    texto(tela, fontes["pequena"], status_som, (LARGURA - 110, 18), cor)


def desenhar_tela_pausa(tela, fontes):
    """Renderiza a sobreposição estilizada de pausa."""
    cx = LARGURA // 2
    cy = ALTURA // 2

    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((10, 10, 20, 190))
    tela.blit(overlay, (0, 0))

    painel = pygame.Rect(cx - 240, cy - 150, 480, 300)
    pygame.draw.rect(tela, (25, 25, 40), painel, border_radius=12)
    pygame.draw.rect(tela, AMARELO_DESTAQUE, painel, 3, border_radius=12)

    texto(tela, fontes["grande"], "PAUSA", (cx, cy - 80), AMARELO_DESTAQUE)
    texto(tela, fontes["media"], "LUTA SUSPENSA", (cx, cy - 25), BRANCO)

    texto(tela, fontes["pequena"], "[P] Continuar Combate", (cx, cy + 30), VERDE_VIDA)
    texto(tela, fontes["pequena"], "[M] Ligar / Desligar Som (Mudo)", (cx, cy + 60), CINZA_CLARO)
    texto(tela, fontes["pequena"], "[+/-] Ajustar Volume do Áudio", (cx, cy + 85), CINZA_CLARO)
    texto(tela, fontes["pequena"], "[ESC] Voltar ao Menu Principal", (cx, cy + 115), (255, 120, 120))


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Punch-Out dos Comediantes")
    relogio = pygame.time.Clock()
    fontes = {
        "titulo": pygame.font.Font(None, 62),
        "grande": pygame.font.Font(None, 78),
        "media": pygame.font.Font(None, 36),
        "pequena": pygame.font.Font(None, 24),
    }

    # Máquina de estados: "menu", "intro", "luta", "vitoria_round", "derrota", "fim"
    estado = "menu"
    opcao_menu = 0  # 0: Jogar, 1: Sair
    opcoes_menu = ["JOGAR", "SAIR"]

    indice = 0
    jogador = Jogador()
    inimigo = Inimigo(LUTADORES[indice])
    pausado = False
    timer_intro = 2.8
    timer_vitoria = 3.0
    tempo_jogo = 0.0

    while True:
        dt = relogio.tick(FPS) / 1000.0
        tempo_jogo += dt
        cx = LARGURA // 2

        # ---------------------------------------------------------
        # PROCESSAMENTO DE EVENTOS
        # ---------------------------------------------------------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                # Controles globais de áudio
                if evento.key == pygame.K_m:
                    audio.alternar_mudo()
                elif evento.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    audio.ajustar_volume(0.1)
                elif evento.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    audio.ajustar_volume(-0.1)

                # Controle de Pausa durante a luta
                if estado == "luta" and evento.key == pygame.K_p:
                    pausado = not pausado
                    if pausado:
                        audio.parar_musica()
                    else:
                        tipo_mus = "chefe" if "Whind" in inimigo.dados["nome"] else "normal"
                        audio.tocar_musica(tipo_mus)

                # Se estiver pausado, ESC retorna ao menu
                if pausado and evento.key == pygame.K_ESCAPE:
                    pausado = False
                    estado = "menu"
                    audio.parar_musica()
                    continue

                # Eventos do Menu Inicial
                if estado == "menu":
                    if evento.key in (pygame.K_UP, pygame.K_w):
                        opcao_menu = (opcao_menu - 1) % len(opcoes_menu)
                        audio.tocar_som("soco_ar")
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        opcao_menu = (opcao_menu + 1) % len(opcoes_menu)
                        audio.tocar_som("soco_ar")
                    elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if opcao_menu == 0:  # Jogar
                            indice = 0
                            jogador = Jogador()
                            inimigo = Inimigo(LUTADORES[indice])
                            estado = "intro"
                            timer_intro = 2.8
                            audio.tocar_som("aviso_golpe")
                        elif opcao_menu == 1:  # Sair
                            pygame.quit()
                            sys.exit()

                # Eventos durante o Combate
                elif estado == "luta" and not pausado:
                    if evento.key in (pygame.K_SPACE, pygame.K_j):
                        jogador.socar(inimigo)
                    elif evento.key in (pygame.K_w, pygame.K_UP):
                        jogador.pular()
                    elif evento.key in (pygame.K_s, pygame.K_DOWN):
                        jogador.abaixar()

                # Avançar apresentação rapidamente
                elif estado == "intro" and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    timer_intro = 0.0

                # Avançar tela de vitória do round
                elif estado == "vitoria_round" and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    timer_vitoria = 0.0

                # Telas de Derrota ou Vitória Final: R recomeça, ESC volta ao menu
                elif estado in ("derrota", "fim"):
                    if evento.key == pygame.K_r:
                        indice = 0
                        jogador = Jogador()
                        inimigo = Inimigo(LUTADORES[indice])
                        estado = "intro"
                        timer_intro = 2.8
                        audio.parar_musica()
                    elif evento.key == pygame.K_ESCAPE:
                        estado = "menu"
                        audio.parar_musica()

            # Suporte ao clique do mouse no Menu Inicial
            if evento.type == pygame.MOUSEBUTTONDOWN and estado == "menu" and evento.button == 1:
                mx, my = evento.pos
                if 270 <= mx <= 530:
                    if 385 <= my <= 435:
                        opcao_menu = 0
                        indice = 0
                        jogador = Jogador()
                        inimigo = Inimigo(LUTADORES[indice])
                        estado = "intro"
                        timer_intro = 2.8
                        audio.tocar_som("aviso_golpe")
                    elif 445 <= my <= 495:
                        pygame.quit()
                        sys.exit()

        # ---------------------------------------------------------
        # ATUALIZAÇÃO E RENDERIZAÇÃO POR ESTADO
        # ---------------------------------------------------------
        if pausado:
            desenhar_tela_pausa(tela, fontes)
            desenhar_hud_audio(tela, fontes)
            pygame.display.flip()
            continue

        # 1. MENU INICIAL
        if estado == "menu":
            tela.fill((15, 15, 25))

            # Detalhes visuais do menu: ringue estilizado no topo
            pygame.draw.line(tela, (220, 50, 50), (40, 140), (LARGURA - 40, 140), 4)
            pygame.draw.line(tela, BRANCO, (40, 160), (LARGURA - 40, 160), 4)
            pygame.draw.line(tela, (50, 90, 220), (40, 180), (LARGURA - 40, 180), 4)

            # Título principal
            texto(tela, fontes["titulo"], "PUNCH-OUT DOS COMEDIANTES", (cx, 65), AMARELO_DESTAQUE)
            texto(tela, fontes["pequena"], "O TORNEIO DO HUMOR BRASILEIRO (3 LUTAS)", (cx, 105), BRANCO)

            # Exibição dos 3 lutadores atuais da jornada
            w_card, h_card = 120, 160
            spr_porchat = pygame.transform.scale(obter_sprite_lutador("Seu Porchat", "espera")["normal"], (w_card, h_card))
            spr_gentili = pygame.transform.scale(obter_sprite_lutador("Mestre Gentili", "espera")["normal"], (w_card, h_card))
            spr_whind = pygame.transform.scale(obter_sprite_lutador("Rei Whind", "espera")["normal"], (w_card, h_card))

            # Disposição dos 3 lutadores lado a lado
            posicoes_x = [cx - 240, cx, cx + 240]
            tela.blit(spr_porchat, spr_porchat.get_rect(center=(posicoes_x[0], 230)))
            tela.blit(spr_gentili, spr_gentili.get_rect(center=(posicoes_x[1], 230)))
            tela.blit(spr_whind, spr_whind.get_rect(center=(posicoes_x[2], 230)))

            texto(tela, fontes["pequena"], "1. Seu Porchat", (posicoes_x[0], 320), (230, 180, 60))
            texto(tela, fontes["pequena"], "2. Mestre Gentili", (posicoes_x[1], 320), (90, 140, 220))
            texto(tela, fontes["pequena"], "3. Rei Whind (Chefe)", (posicoes_x[2], 320), (170, 90, 210))

            # Opções do menu centralizadas abaixo dos 3 lutadores
            for i, opt in enumerate(opcoes_menu):
                y_opt = 410 + i * 58
                selecionado = (i == opcao_menu)
                cor_fundo = (50, 70, 120) if selecionado else (30, 30, 45)
                cor_borda = AMARELO_DESTAQUE if selecionado else (70, 70, 90)
                cor_txt = AMARELO_DESTAQUE if selecionado else BRANCO

                btn_rect = pygame.Rect(cx - 130, y_opt - 22, 260, 46)
                pygame.draw.rect(tela, cor_fundo, btn_rect, border_radius=8)
                pygame.draw.rect(tela, cor_borda, btn_rect, 2, border_radius=8)

                marcador = "► " if selecionado else ""
                texto(tela, fontes["media"], f"{marcador}{opt}", (cx, y_opt), cor_txt)

            # Instruções e rodapé
            texto(tela, fontes["pequena"], "Use W/S ou Setas para navegar e ENTER / ESPAÇO para confirmar", (cx, 545), CINZA_CLARO)
            texto(tela, fontes["pequena"], "100% Procedural | Código e Áudio Sintetizados", (cx, 575), (140, 140, 160))
            desenhar_hud_audio(tela, fontes)

        # 2. INTRODUÇÃO DA LUTA
        elif estado == "intro":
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

        # 3. COMBATE EM TEMPO REAL
        elif estado == "luta":
            # Leitura contínua das teclas de esquiva lateral
            teclas = pygame.key.get_pressed()
            esquerda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
            direita = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
            jogador.posicao = -1 if esquerda and not direita else 1 if direita and not esquerda else 0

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

        # 4. VITÓRIA DO ROUND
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

        # 5. DERROTA DO JOGADOR
        elif estado == "derrota":
            tela.fill(COR_DERROTA)
            texto(tela, fontes["grande"], "NOCAUTE!", (cx, 230), (255, 80, 80))
            texto(tela, fontes["media"], "Você foi ao chão!", (cx, 290))
            texto(tela, fontes["pequena"], "Pressione [R] para tentar novamente  |  [ESC] Voltar ao Menu", (cx, 360), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

        # 6. VITÓRIA FINAL / CAMPEÃO
        elif estado == "fim":
            tela.fill(COR_VITORIA)
            texto(tela, fontes["grande"], "CAMPEÃO SUPREMO!", (cx, 210), AMARELO_DESTAQUE)
            texto(tela, fontes["media"], "Você derrotou todos os comediantes e o lendário Rei Whind!", (cx, 275))
            texto(tela, fontes["pequena"], "O cinturão definitivo do humor é seu!", (cx, 330), BRANCO)
            texto(tela, fontes["pequena"], "Pressione [R] para jogar novamente  |  [ESC] Voltar ao Menu", (cx, 400), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

        pygame.display.flip()


if __name__ == "__main__":
    main()
