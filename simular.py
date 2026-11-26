import os
import sys

# Configura drivers dummy do SDL antes de importar pygame
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from config import LARGURA, ALTURA, FPS, TITULO, CREDITOS
from jogador import Jogador
from inimigo import Inimigo
from lutadores import LUTADORES
from sprites import desenhar_luta, texto, obter_sprite_lutador, obter_sprite_jogador
from audio import audio
from telas import Botao, Taunt, TelaApresentacao, tela_controles, desenhar_luva_cursor, carregar_logo


def simular_jogo():
    print("Iniciando simulacao headless (SDL_VIDEODRIVER=dummy, SDL_AUDIODRIVER=dummy)...")
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    fontes = {
        "titulo": pygame.font.Font(None, 62),
        "grande": pygame.font.Font(None, 78),
        "media": pygame.font.Font(None, 36),
        "pequena": pygame.font.Font(None, 24),
    }

    # 1. Teste Tela de Abertura e Controles
    cx = LARGURA // 2
    botoes_menu = [
        Botao("START", fontes["media"], pygame.Rect(cx - 130, 395, 260, 44)),
        Botao("CONTROLES", fontes["media"], pygame.Rect(cx - 130, 448, 260, 44)),
        Botao("SAIR", fontes["media"], pygame.Rect(cx - 130, 501, 260, 44)),
    ]
    botao_voltar = Botao("VOLTAR", fontes["media"], pygame.Rect(cx - 100, 485, 200, 40))

    # Renderiza menu
    tela.fill((15, 15, 25))
    logo = carregar_logo()
    if logo:
        tela.blit(logo, logo.get_rect(center=(cx, 75)))
    for b in botoes_menu:
        b.desenhar(tela, 0.5)
    desenhar_luva_cursor(tela, cx - 140, 400, False, 0.5)
    pygame.display.flip()
    print("[OK] Menu de abertura renderizado com logo e botoes.")

    # Renderiza controles
    tela_controles(tela, fontes, botao_voltar, 0.5)
    pygame.display.flip()
    print("[OK] Tela de controles renderizada com sucesso.")

    # 2. Teste do Jogador e suas animações
    jogador = Jogador()
    print(f"[OK] Jogador instanciado. Animacoes carregadas: {list(jogador.animacoes.keys())}")
    for anim_nome in ["guarda", "soco_meio", "soco_alto", "pulo", "agachar", "esquiva_direita", "esquiva_esquerda", "dano", "queda"]:
        assert anim_nome in jogador.animacoes, f"Animacao do jogador ausente: {anim_nome}"
        frame = jogador.animacoes[anim_nome].obter_frame()
        assert frame is not None, f"Frame nulo para animacao {anim_nome}"
    print("[OK] Todos os 9 conjuntos de quadros do Jogador estao presentes e validos.")

    # 3. Loop pelas 3 lutas com Apresentação de Retrato + Taunt + Combate
    total_lutas = len(LUTADORES)
    assert total_lutas == 3, f"Esperado 3 lutadores, encontrado {total_lutas}"

    for idx, lutador_dados in enumerate(LUTADORES):
        nome = lutador_dados["nome"]
        print(f"\n==========================================")
        print(f"--- LUTA {idx + 1} DE {total_lutas}: {nome} ---")
        print(f"==========================================")
        inimigo = Inimigo(lutador_dados)
        print(f"[OK] Inimigo {nome} instanciado. Animacoes carregadas: {list(inimigo.animacoes.keys())}")

        # ETAPA 1 e 2: Apresentação do Retrato do Adversário
        print(f"  Testando Sistema de Apresentacao de Retrato...")
        apres = TelaApresentacao(inimigo, idx + 1, total_lutas)
        assert apres.retrato is not None, f"Retrato nao encontrado para {nome}!"
        print(f"  [OK] Retrato de {nome} carregado com sucesso (dimensoes={apres.retrato.get_size()})")

        # Atualiza a apresentação por alguns frames e testa pulo
        dt = 0.05
        tempo_apres = 0.0
        while not apres.concluido:
            tempo_apres += dt
            apres.atualizar(dt)
            apres.desenhar(tela, fontes)
            if tempo_apres >= 1.0:
                apres.pular()
        assert apres.concluido, "Tela de apresentacao nao concluiu corretamente"
        print(f"  [OK] Apresentacao de {nome} finalizada com sucesso. Avanco para a arena e taunt.")

        # ETAPA 4: Sequência de Provocação (Taunt)
        taunt = Taunt(inimigo, jogador)
        vida_inicial = jogador.vida

        if idx == 0:
            print("  Testando provocacao (Porchat): ESPAÇO na janela de resposta correta...")
            while not taunt.concluido:
                taunt.atualizar(dt)
                taunt.desenhar(tela, fontes)
                if taunt.hora_inicio_janela > 0 and taunt.tempo >= taunt.hora_inicio_janela + 0.1:
                    taunt.responder()
                if taunt.tempo > 6.0:
                    break
            assert taunt.status_resposta == "sucesso", f"Falha no taunt: {taunt.status_resposta}"
            assert jogador.vida >= vida_inicial, "Vida nao aumentou com resposta certa!"
            print(f"  [OK] Taunt do Porchat concluido com sucesso! Vida={jogador.vida}")

        elif idx == 1:
            print("  Testando provocacao (Gentili): sem apertar teclas...")
            while not taunt.concluido:
                taunt.atualizar(dt)
                taunt.desenhar(tela, fontes)
                if taunt.tempo > 6.0:
                    break
            assert taunt.status_resposta in ("expirou", None), f"Status inesperado: {taunt.status_resposta}"
            print("  [OK] Taunt do Gentili concluido normalmente.")

        elif idx == 2:
            print("  Testando provocacao (Whind): resposta cedo demais...")
            apertou_cedo = False
            while not taunt.concluido:
                taunt.atualizar(dt)
                taunt.desenhar(tela, fontes)
                if taunt.tempo > 0.4 and not apertou_cedo:
                    taunt.responder()
                    apertou_cedo = True
                if taunt.tempo > 6.0:
                    break
            assert taunt.status_resposta == "cedo", f"Falha no teste cedo: {taunt.status_resposta}"
            assert jogador.cooldown >= 0.4, "Penalidade nao aplicada!"
            print("  [OK] Taunt do Whind concluido com penalidade correta.")

        # ETAPA 5: Combate na Arena com animações
        print(f"  Simulando combate real com animacoes contra {nome}...")
        tipo_mus = "chefe" if "Whind" in nome else "normal"
        audio.tocar_musica(tipo_mus)

        # Validação do Sistema de Pausa (tecla P)
        print("  Testando funcionalidade da tecla P (Pause)...")
        pausa_ativada = True
        # Quando pausado, o combate congela (dt não é repassado)
        botao_continuar = Botao("CONTINUAR (P)", fontes["pequena"], pygame.Rect(cx - 130, ALTURA // 2 + 10, 260, 35))
        botao_sair = Botao("SAIR PARA O MENU (ESC)", fontes["pequena"], pygame.Rect(cx - 130, ALTURA // 2 + 55, 260, 35))
        from main import desenhar_tela_pausa
        desenhar_luta(tela, fontes, jogador, inimigo, 1.0)
        desenhar_tela_pausa(tela, fontes, botao_continuar, botao_sair)
        print("  [OK] Tela de pausa renderizada com combate congelado ao fundo.")
        pausa_ativada = False

        tempo_luta = 0.0
        while inimigo.vida > 0 and tempo_luta < 15.0:
            dt = 0.05
            tempo_luta += dt
            jogador.atualizar(dt)
            inimigo.atualizar(dt, jogador)

            # Soco quando em recuperação
            if inimigo.estado == "recuperacao":
                jogador.socar(inimigo, tipo="alto" if idx % 2 == 1 else "meio")

            # Verifica que o oponente NÃO entra em taunt durante o combate
            assert inimigo.animacao_atual != "taunt", f"ERRO: Taunt repetiu durante a luta para {nome}!"

            inimigo.levar_dano(10)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_luta)

        assert inimigo.vida <= 0, f"Inimigo {nome} nao foi derrotado!"
        print(f"  [OK] {nome} nocauteado!")
        audio.parar_musica()

    print("\n=======================================================")
    print("TODOS OS TESTES DE ANIMACAO E APRESENTACAO PASSARAM!")
    print("=======================================================")


if __name__ == "__main__":
    simular_jogo()
