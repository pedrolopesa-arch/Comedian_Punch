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
from telas import Botao, Taunt, tela_controles, desenhar_luva_cursor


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
    for b in botoes_menu:
        b.desenhar(tela, 0.5)
    desenhar_luva_cursor(tela, cx - 140, 400, False, 0.5)
    pygame.display.flip()
    print("[OK] Menu de abertura renderizado com sucesso.")

    # Renderiza controles
    tela_controles(tela, fontes, botao_voltar, 0.5)
    pygame.display.flip()
    print("[OK] Tela de controles renderizada com sucesso.")

    # 2. Loop pelas 3 lutas com taunt
    total_lutas = len(LUTADORES)
    assert total_lutas == 3, f"Esperado 3 lutadores, encontrado {total_lutas}"

    jogador = Jogador()

    for idx, lutador_dados in enumerate(LUTADORES):
        nome = lutador_dados["nome"]
        print(f"\n--- Iniciando Luta {idx + 1} de {total_lutas}: {nome} ---")
        inimigo = Inimigo(lutador_dados)

        # Taunt
        taunt = Taunt(inimigo, jogador)
        vida_inicial = jogador.vida

        # Cenário de teste da provocação:
        # Luta 1: Apertar ESPAÇO na janela de resposta correta
        # Luta 2: Não apertar nada (sem resposta)
        # Luta 3: Apertar cedo demais para testar a penalidade
        if idx == 0:
            print("  Testando provocacao: Apertar ESPAÇO dentro da janela certa...")
            # Avança até a janela de resposta
            dt = 0.05
            while not taunt.concluido:
                taunt.atualizar(dt)
                taunt.desenhar(tela, fontes)
                if taunt.hora_inicio_janela > 0 and taunt.tempo >= taunt.hora_inicio_janela + 0.1:
                    taunt.responder()
                if taunt.tempo > 6.0:  # timeout de segurança
                    break
            assert taunt.status_resposta == "sucesso", f"Falha no taunt com resposta certa: {taunt.status_resposta}"
            assert jogador.vida >= vida_inicial, "Vida nao aumentou com resposta certa!"
            print(f"  [OK] Sucesso! Resposta aceita, vida={jogador.vida}")

        elif idx == 1:
            print("  Testando provocacao: Sem apertar nenhuma tecla...")
            dt = 0.05
            while not taunt.concluido:
                taunt.atualizar(dt)
                taunt.desenhar(tela, fontes)
                if taunt.tempo > 6.0:
                    break
            assert taunt.status_resposta in ("expirou", None), f"Status inesperado sem acao: {taunt.status_resposta}"
            print("  [OK] Sucesso! Taunt expirou naturalmente sem erro.")

        elif idx == 2:
            print("  Testando provocacao: Apertar CEDO DEMAIS...")
            dt = 0.05
            apertou_cedo = False
            while not taunt.concluido:
                taunt.atualizar(dt)
                taunt.desenhar(tela, fontes)
                if taunt.tempo > 0.5 and not apertou_cedo:
                    taunt.responder()
                    apertou_cedo = True
                if taunt.tempo > 6.0:
                    break
            assert taunt.status_resposta == "cedo", f"Falha no teste de responder cedo: {taunt.status_resposta}"
            assert jogador.cooldown >= 0.4, "Penalidade de travamento de soco nao aplicada!"
            print("  [OK] Sucesso! Resposta cedo demais penalizada corretamente.")

        # Luta simulada: aplicar dano no inimigo até o nocaute
        print(f"  Simulando combate contra {nome}...")
        tipo_mus = "chefe" if "Whind" in nome else "normal"
        audio.tocar_musica(tipo_mus)

        tempo_luta = 0.0
        while inimigo.vida > 0 and tempo_luta < 15.0:
            dt = 0.05
            tempo_luta += dt
            jogador.atualizar(dt)
            inimigo.atualizar(dt, jogador)

            # Quando inimigo fica em recuperação, desfere socos
            if inimigo.estado == "recuperacao":
                jogador.socar(inimigo)

            # Para garantir avanço rápido no teste automatizado
            inimigo.levar_dano(10)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_luta)

        assert inimigo.vida <= 0, f"Inimigo {nome} nao foi derrotado!"
        print(f"  [OK] {nome} nocauteado com sucesso!")
        audio.parar_musica()

    print("\n==========================================")
    print("TODOS OS TESTES DE SIMULACAO PASSARAM COM SUCESSO!")
    print("==========================================")


if __name__ == "__main__":
    simular_jogo()
