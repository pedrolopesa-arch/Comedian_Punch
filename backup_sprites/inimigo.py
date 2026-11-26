import random
from audio import audio

class Inimigo:
    def __init__(self, dados):
        self.dados = dados
        self.vida_max = dados["vida"]
        self.vida = self.vida_max
        self.estado = "espera"  # espera -> aviso -> ataque -> recuperacao
        self.tempo = dados.get("espera", 1.0)
        self.lado = 0
        self.timer_flash = 0.0

        # Controle de golpes e sequências
        self.golpe_atual = "gancho_esquerdo"
        self.fila_golpes = []  # Para sequências de golpe duplo
        self.aviso_texto = "!"
        self.tipo_aviso = "gancho_esquerdo"

        # Fraquezas e vulnerabilidade
        self.golpe_anterior = None
        self.acertou_fraqueza = False
        self.eh_golpe_duplo_atual = False

        # Mecânica especial de Segunda Fase (Rei Whind)
        self.tem_fase2 = "fase2_espera" in dados
        self.fase2_ativada = False
        self.timer_aviso_fase2 = 0.0

    def aplicar_atraso_primeiro_ataque(self, segundos):
        """Atrasa o início do primeiro golpe em virtude de uma boa resposta no taunt."""
        self.tempo += segundos

    def levar_dano(self, valor):
        """Aplica dano ao oponente e verifica a transição para a Fase 2."""
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.15

        if self.tem_fase2 and not self.fase2_ativada and self.vida <= (self.vida_max / 2):
            self.fase2_ativada = True
            self.timer_aviso_fase2 = 2.0  # Exibe mensagem na tela

    def obter_parametro(self, chave_normal, chave_fase2=None):
        """Retorna o parâmetro correspondente à fase atual do lutador."""
        if self.fase2_ativada and chave_fase2 and chave_fase2 in self.dados:
            return self.dados[chave_fase2]
        return self.dados.get(chave_normal)

    def sortear_proximo_golpe(self):
        """Sorteia o golpe de acordo com a distribuição de probabilidades da fase."""
        tabela = self.obter_parametro("probabilidades_golpes", "fase2_probabilidades_golpes")
        if not tabela:
            tabela = {"gancho_esquerdo": 0.5, "gancho_direito": 0.5}

        golpes = list(tabela.keys())
        pesos = list(tabela.values())
        escolha = random.choices(golpes, weights=pesos, k=1)[0]

        if escolha == "golpe_duplo":
            # Gera 2 golpes para o combo rápido
            opcoes_individuais = [g for g in golpes if g != "golpe_duplo"]
            if not opcoes_individuais:
                opcoes_individuais = ["gancho_esquerdo", "gancho_direito"]
            g1 = random.choice(opcoes_individuais)
            g2 = random.choice(opcoes_individuais)
            self.fila_golpes = [g1, g2]
            self.eh_golpe_duplo_atual = True
            self.iniciar_golpe(self.fila_golpes.pop(0), eh_duplo=True)
        else:
            self.fila_golpes = []
            self.eh_golpe_duplo_atual = False
            self.iniciar_golpe(escolha, eh_duplo=False)

    def iniciar_golpe(self, tipo_golpe, eh_duplo=False):
        """Inicia a fase de aviso do golpe com velocidade da fase atual."""
        self.golpe_atual = tipo_golpe
        self.tipo_aviso = tipo_golpe
        self.estado = "aviso"
        audio.tocar_som("aviso_golpe")

        tempo_aviso_base = self.obter_parametro("aviso", "fase2_aviso") or 0.6
        if eh_duplo:
            self.tempo = max(0.25, tempo_aviso_base * 0.85)
        else:
            self.tempo = tempo_aviso_base

        if tipo_golpe == "gancho_esquerdo":
            self.lado = -1
            self.aviso_texto = "◄"
        elif tipo_golpe == "gancho_direito":
            self.lado = 1
            self.aviso_texto = "►"
        elif tipo_golpe == "soco_alto":
            self.lado = 0
            self.aviso_texto = "▼"
        elif tipo_golpe == "soco_baixo":
            self.lado = 0
            self.aviso_texto = "▲"

    def verificar_acerto(self, jogador):
        """Avalia se o jogador esquivou e se atingiu a fraqueza do inimigo."""
        desviou = False
        if self.golpe_atual == "gancho_esquerdo":
            desviou = (jogador.posicao == 1)
        elif self.golpe_atual == "gancho_direito":
            desviou = (jogador.posicao == -1)
        elif self.golpe_atual == "soco_alto":
            desviou = jogador.abaixado
        elif self.golpe_atual == "soco_baixo":
            desviou = jogador.pulando

        dano_golpe = self.obter_parametro("dano", "fase2_dano") or 10

        if not desviou:
            jogador.levar_dano(dano_golpe)
            self.acertou_fraqueza = False
            return False
        else:
            # Jogador desviou com sucesso!
            # Verifica se atingiu a fraqueza do oponente
            fraqueza = self.obter_parametro("fraqueza_golpe", "fase2_fraqueza")
            if (self.eh_golpe_duplo_atual and fraqueza == "golpe_duplo") or (self.golpe_atual == fraqueza):
                self.acertou_fraqueza = True
            return True

    def atualizar(self, dt, jogador):
        """Atualização de tempo e transições de estado da máquina de combate."""
        self.tempo -= dt
        self.timer_flash = max(0.0, self.timer_flash - dt)
        if self.timer_aviso_fase2 > 0:
            self.timer_aviso_fase2 -= dt

        if self.tempo > 0:
            return

        if self.estado == "espera":
            self.sortear_proximo_golpe()

        elif self.estado == "aviso":
            self.estado = "ataque"
            self.tempo = 0.22
            self.verificar_acerto(jogador)

        elif self.estado == "ataque":
            if self.fila_golpes:
                # Próximo ataque da sequência rápida
                proximo = self.fila_golpes.pop(0)
                self.iniciar_golpe(proximo, eh_duplo=True)
            else:
                # Entra em recuperação (vulnerável para contra-ataque do jogador)
                self.estado = "recuperacao"
                if self.acertou_fraqueza:
                    # Tempo estendido devido à fraqueza
                    tempo_recup = self.obter_parametro("recuperacao_fraqueza", "fase2_recuperacao_fraqueza") or 1.6
                else:
                    tempo_recup = self.obter_parametro("tempo_recuperacao") or 0.85

                self.tempo = tempo_recup

        elif self.estado == "recuperacao":
            self.estado = "espera"
            self.acertou_fraqueza = False
            self.eh_golpe_duplo_atual = False
            tempo_espera = self.obter_parametro("espera", "fase2_espera") or 1.0
            self.tempo = tempo_espera
