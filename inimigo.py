import random
from audio import audio
from animacoes import carregar_sprites_porchat, carregar_sprites_danilo, carregar_sprites_whind

class Inimigo:
    def __init__(self, dados):
        self.dados = dados
        self.vida_max = dados["vida"]
        self.vida = self.vida_max
        self.estado = "espera"  # espera -> aviso -> ataque -> recuperacao -> queda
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
        self.desviou_ultimo_golpe = False
        self.atordoado = False
        self.timer_atordoamento = 0.0
        self.atordoamento_aplicado_nesta_abertura = False
        self.eh_golpe_duplo_atual = False

        # Mecânica especial de Segunda Fase (Rei Whind)
        self.tem_fase2 = "fase2_espera" in dados
        self.fase2_ativada = False
        self.timer_aviso_fase2 = 0.0

        # Carregamento do conjunto de animações exclusivo de cada adversário
        nome = dados["nome"]
        if "Porchat" in nome:
            self.animacoes = carregar_sprites_porchat(escala=2.1)
        elif "Gentili" in nome:
            self.animacoes = carregar_sprites_danilo(escala=1.0)
        elif "Whind" in nome:
            self.animacoes = carregar_sprites_whind(escala=1.0)
        else:
            self.animacoes = {}

        self.animacao_atual = "espera"

    def definir_animacao(self, nome_anim):
        if nome_anim != self.animacao_atual and nome_anim in self.animacoes:
            self.animacao_atual = nome_anim
            self.animacoes[nome_anim].resetar()

    def aplicar_atraso_primeiro_ataque(self, segundos):
        """Atrasa o início do primeiro golpe em virtude de uma boa resposta no taunt."""
        self.tempo += segundos

    def levar_dano(self, valor, aplicar_atordoamento=False):
        """Aplica dano ao oponente e verifica a transição para a Fase 2."""
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.18
        if "dano" in self.animacoes:
            self.definir_animacao("dano")
            self.animacoes["dano"].resetar()

        if self.vida <= 0:
            self.estado = "queda"
            self.atordoado = False
            self.timer_atordoamento = 0.0
            if "queda" in self.animacoes:
                self.definir_animacao("queda")

        if self.tem_fase2 and not self.fase2_ativada and self.vida <= (self.vida_max / 2):
            self.fase2_ativada = True
            self.timer_aviso_fase2 = 2.0  # Exibe mensagem na tela

        if self.vida > 0 and self.estado == "recuperacao" and aplicar_atordoamento:
            duracao = self.duracao_atordoamento_contra()
            if duracao > 0:
                self.atordoado = True
                self.atordoamento_aplicado_nesta_abertura = True
                self.timer_atordoamento = duracao
                self.tempo = max(self.tempo, duracao)
                if "recuperacao" in self.animacoes:
                    self.definir_animacao("recuperacao")

    def vida_critica_ativa(self):
        """Retorna se o lutador estÃ¡ no trecho de vida que resiste a stun comum."""
        if self.dados.get("vida_critica_apenas_fase2", False) and not self.fase2_ativada:
            return False
        limite = self.dados.get("limite_vida_critica", 0.45)
        return self.vida <= self.vida_max * limite

    def duracao_atordoamento_contra(self):
        """Calcula o stun permitido apÃ³s esquiva e contra-ataque."""
        if self.estado != "recuperacao" or self.atordoamento_aplicado_nesta_abertura or not self.desviou_ultimo_golpe:
            return 0.0
        critico = self.vida_critica_ativa()
        if self.acertou_fraqueza:
            chave = "duracao_atordoamento_fraqueza_critico" if critico else "duracao_atordoamento_fraqueza"
            return self.dados.get(chave, 0.65 if critico else 1.8)
        if critico:
            return 0.0
        return self.dados.get("duracao_atordoamento", 1.2)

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
        self.desviou_ultimo_golpe = False
        self.acertou_fraqueza = False
        self.atordoado = False
        self.timer_atordoamento = 0.0
        self.tipo_aviso = tipo_golpe
        self.estado = "aviso"
        audio.tocar_som("aviso_golpe")

        # Define a animação correspondente se disponível
        if tipo_golpe in self.animacoes:
            self.definir_animacao(tipo_golpe)
        elif "soco" in self.animacoes:
            self.definir_animacao("soco")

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
            self.desviou_ultimo_golpe = False
            return False
        else:
            self.desviou_ultimo_golpe = True
            fraqueza = self.obter_parametro("fraqueza_golpe", "fase2_fraqueza")
            if (self.eh_golpe_duplo_atual and fraqueza == "golpe_duplo") or (self.golpe_atual == fraqueza):
                self.acertou_fraqueza = True
            return True

    def atualizar(self, dt, jogador):
        """Atualização de tempo, quadros de animação e transições de estado da máquina de combate."""
        self.tempo -= dt
        self.timer_flash = max(0.0, self.timer_flash - dt)
        if self.atordoado:
            self.timer_atordoamento = max(0.0, self.timer_atordoamento - dt)
            if self.timer_atordoamento <= 0:
                self.atordoado = False
                if self.estado == "recuperacao":
                    self.definir_animacao("espera")
        if self.timer_aviso_fase2 > 0:
            self.timer_aviso_fase2 -= dt

        # Atualiza o ciclo de animação ativa
        if self.animacao_atual in self.animacoes:
            self.animacoes[self.animacao_atual].atualizar(dt)

        if self.vida <= 0:
            self.estado = "queda"
            if "queda" in self.animacoes:
                self.definir_animacao("queda")
            return

        if self.tempo > 0:
            return

        if self.estado == "espera":
            self.sortear_proximo_golpe()

        elif self.estado == "aviso":
            self.estado = "ataque"
            self.tempo = 0.24
            self.verificar_acerto(jogador)

        elif self.estado == "ataque":
            if self.fila_golpes:
                proximo = self.fila_golpes.pop(0)
                self.iniciar_golpe(proximo, eh_duplo=True)
            else:
                self.estado = "recuperacao"
                self.atordoado = False
                self.atordoamento_aplicado_nesta_abertura = False
                self.definir_animacao("espera")
                self.tempo = self.obter_parametro("tempo_recuperacao") or 1.2

        elif self.estado == "recuperacao":
            self.estado = "espera"
            self.acertou_fraqueza = False
            self.desviou_ultimo_golpe = False
            self.atordoado = False
            self.timer_atordoamento = 0.0
            self.atordoamento_aplicado_nesta_abertura = False
            self.definir_animacao("espera")
            self.tempo = self.obter_parametro("espera", "fase2_espera") or 1.0

    def obter_frame_atual(self):
        """Retorna o quadro de imagem atual renderizado da animação."""
        # Se um conjunto não tiver quadros de queda, deixa o renderer usar a pose de fallback.
        if self.vida <= 0 and "queda" not in self.animacoes:
            return None
        if self.animacao_atual in self.animacoes:
            flash = (self.timer_flash > 0)
            frame = self.animacoes[self.animacao_atual].obter_frame(flash=flash)
            if frame:
                return frame
        return None
