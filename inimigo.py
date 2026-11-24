import random

# Tipos de golpes disponíveis no jogo:
# - gancho_esquerdo: exige esquivar para a direita
# - gancho_direito: exige esquivar para a esquerda
# - soco_alto: exige abaixar
# - soco_baixo: exige pular
# - golpe_duplo: dois golpes em sequência rápida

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
        self.fila_golpes = []  # Para golpes duplos ou sequências
        self.aviso_texto = "!"
        self.tipo_aviso = "gancho_esquerdo"

    def levar_dano(self, valor):
        """Aplica dano ao inimigo e aciona o flash branco."""
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.15

    def sortear_proximo_golpe(self):
        """Escolhe o próximo golpe com base no repertório do lutador."""
        golpes_disponiveis = self.dados.get("golpes", ["gancho_esquerdo", "gancho_direito"])
        escolha = random.choice(golpes_disponiveis)
        
        if escolha == "golpe_duplo":
            # Gera 2 golpes para a sequência
            opcoes_sub = [g for g in golpes_disponiveis if g != "golpe_duplo"]
            if not opcoes_sub:
                opcoes_sub = ["gancho_esquerdo", "gancho_direito"]
            g1 = random.choice(opcoes_sub)
            g2 = random.choice(opcoes_sub)
            self.fila_golpes = [g1, g2]
            self.iniciar_golpe(self.fila_golpes.pop(0), eh_duplo=True)
        else:
            self.fila_golpes = []
            self.iniciar_golpe(escolha, eh_duplo=False)

    def iniciar_golpe(self, tipo_golpe, eh_duplo=False):
        """Configura os parâmetros do golpe para o aviso e impacto."""
        self.golpe_atual = tipo_golpe
        self.tipo_aviso = tipo_golpe
        self.estado = "aviso"
        # Ajusta tempo de aviso (mais rápido se for golpe duplo ou lutador ágil)
        tempo_base_aviso = self.dados.get("aviso", 0.6)
        if eh_duplo:
            self.tempo = max(0.28, tempo_base_aviso * 0.85)
        else:
            self.tempo = tempo_base_aviso

        # Lado e representação visual
        if tipo_golpe == "gancho_esquerdo":
            self.lado = -1
            self.aviso_texto = "◄"
        elif tipo_golpe == "gancho_direito":
            self.lado = 1
            self.aviso_texto = "►"
        elif tipo_golpe == "soco_alto":
            self.lado = 0
            self.aviso_texto = "▼"  # Exige abaixar
        elif tipo_golpe == "soco_baixo":
            self.lado = 0
            self.aviso_texto = "▲"  # Exige pular

    def verificar_acerto(self, jogador):
        """Verifica se o jogador conseguiu desviar do golpe específico."""
        desviou = False
        if self.golpe_atual == "gancho_esquerdo":
            # Golpe vindo da esquerda do inimigo (lado -1 da tela): jogador deve desviar para a direita (+1)
            desviou = (jogador.posicao == 1)
        elif self.golpe_atual == "gancho_direito":
            # Golpe vindo da direita do inimigo (lado +1): jogador deve desviar para a esquerda (-1)
            desviou = (jogador.posicao == -1)
        elif self.golpe_atual == "soco_alto":
            # Soco alto: jogador deve estar abaixado
            desviou = jogador.abaixado
        elif self.golpe_atual == "soco_baixo":
            # Soco baixo: jogador deve estar pulando
            desviou = jogador.pulando

        if not desviou:
            jogador.levar_dano(self.dados.get("dano", 10))
            return False
        return True

    def atualizar(self, dt, jogador):
        """Máquina de estados da luta do adversário."""
        self.tempo -= dt
        self.timer_flash = max(0.0, self.timer_flash - dt)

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
                # Dispara o próximo golpe da combinação rápida
                proximo = self.fila_golpes.pop(0)
                self.iniciar_golpe(proximo, eh_duplo=True)
            else:
                # Fim do ataque, entra no período de recuperação (vulnerável)
                self.estado = "recuperacao"
                # Tempo de vulnerabilidade configurável por lutador
                tempo_recup = self.dados.get("tempo_recuperacao", 0.9)
                self.tempo = tempo_recup

        elif self.estado == "recuperacao":
            self.estado = "espera"
            self.tempo = self.dados.get("espera", 1.0)
