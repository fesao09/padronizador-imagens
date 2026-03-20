import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageChops

TAMANHO_FINAL = 1000
QUALIDADE_JPEG = 95
MARGEM_INTERNA = 80


def abrir_imagem_corrigindo_exif(caminho):
    img = Image.open(caminho)

    try:
        exif = img.getexif()
        orientation = exif.get(274)

        if orientation == 3:
            img = img.rotate(180, expand=True)
        elif orientation == 6:
            img = img.rotate(270, expand=True)
        elif orientation == 8:
            img = img.rotate(90, expand=True)
    except Exception:
        pass

    return img


def remover_bordas_vazias(img):
    if "A" in img.getbands():
        alpha = img.getchannel("A")
        bbox = alpha.getbbox()
        if bbox:
            img = img.crop(bbox)

    rgb = img.convert("RGB")
    largura, altura = rgb.size

    cantos = [
        rgb.getpixel((0, 0)),
        rgb.getpixel((largura - 1, 0)),
        rgb.getpixel((0, altura - 1)),
        rgb.getpixel((largura - 1, altura - 1)),
    ]

    fundo_estimado = tuple(sum(c[i] for c in cantos) // 4 for i in range(3))
    fundo = Image.new("RGB", rgb.size, fundo_estimado)

    diff = ImageChops.difference(rgb, fundo)
    bbox = diff.getbbox()

    if bbox:
        esquerda, topo, direita, baixo = bbox
        margem = 5
        esquerda = max(0, esquerda - margem)
        topo = max(0, topo - margem)
        direita = min(rgb.size[0], direita + margem)
        baixo = min(rgb.size[1], baixo + margem)

        if direita > esquerda and baixo > topo:
            img = img.crop((esquerda, topo, direita, baixo))

    return img


def redimensionar_e_centralizar(img, tamanho_final=1000, margem_interna=80):
    img = remover_bordas_vazias(img)
    img = img.convert("RGBA")

    area_util = tamanho_final - margem_interna
    largura, altura = img.size

    if largura == 0 or altura == 0:
        raise ValueError("Imagem inválida com largura/altura zero.")

    proporcao = min(area_util / largura, area_util / altura)
    nova_largura = max(1, int(largura * proporcao))
    nova_altura = max(1, int(altura * proporcao))

    img_redimensionada = img.resize((nova_largura, nova_altura), Image.LANCZOS)

    fundo_branco = Image.new("RGB", (tamanho_final, tamanho_final), (255, 255, 255))

    x = (tamanho_final - nova_largura) // 2
    y = (tamanho_final - nova_altura) // 2

    fundo_branco.paste(img_redimensionada, (x, y), img_redimensionada)

    return fundo_branco


def gerar_nome_saida(caminho_arquivo, pasta_saida):
    nome_base = os.path.splitext(os.path.basename(caminho_arquivo))[0]
    return os.path.join(pasta_saida, f"{nome_base}.jpg")


def processar_uma_imagem(caminho_entrada, pasta_saida, tamanho_final=1000):
    img = abrir_imagem_corrigindo_exif(caminho_entrada)
    img_final = redimensionar_e_centralizar(
        img,
        tamanho_final=tamanho_final,
        margem_interna=MARGEM_INTERNA
    )

    caminho_saida = gerar_nome_saida(caminho_entrada, pasta_saida)
    img_final.save(caminho_saida, "JPEG", quality=QUALIDADE_JPEG, subsampling=0, optimize=True)
    return caminho_saida


class AplicacaoPadronizarImagens:
    def __init__(self, root):
        self.root = root
        self.root.title("Padronizador de Imagens 1000x1000")
        self.root.geometry("900x650")
        self.root.minsize(820, 580)
        self.root.resizable(True, True)

        self.arquivos = []
        self.pasta_saida = ""

        self.criar_interface()

    def criar_interface(self):
        frame_principal = ttk.Frame(self.root, padding=16)
        frame_principal.pack(fill="both", expand=True)

        titulo = ttk.Label(
            frame_principal,
            text="Padronizar imagens para 1000x1000 JPEG com fundo branco",
            font=("Segoe UI", 13, "bold")
        )
        titulo.pack(anchor="w", pady=(0, 12))

        descricao = ttk.Label(
            frame_principal,
            text=(
                "Selecione várias imagens, escolha a pasta de saída e clique em Processar.\n"
                "A aplicação centraliza o produto, cria fundo branco e salva em JPEG."
            ),
            justify="left"
        )
        descricao.pack(anchor="w", pady=(0, 16))

        frame_botoes = ttk.Frame(frame_principal)
        frame_botoes.pack(fill="x", pady=(0, 10))

        self.btn_selecionar = ttk.Button(
            frame_botoes,
            text="Selecionar imagens",
            command=self.selecionar_imagens
        )
        self.btn_selecionar.pack(side="left", padx=(0, 8))

        self.btn_pasta = ttk.Button(
            frame_botoes,
            text="Escolher pasta de saída",
            command=self.selecionar_pasta_saida
        )
        self.btn_pasta.pack(side="left")

        info_arquivos_label = ttk.Label(frame_principal, text="Arquivos selecionados:")
        info_arquivos_label.pack(anchor="w")

        frame_lista = ttk.Frame(frame_principal)
        frame_lista.pack(fill="both", expand=True, pady=(4, 12))

        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        self.lista_arquivos = tk.Listbox(
            frame_lista,
            height=12,
            yscrollcommand=scrollbar.set
        )
        self.lista_arquivos.pack(side="left", fill="both", expand=True)

        scrollbar.config(command=self.lista_arquivos.yview)

        self.label_pasta_saida = ttk.Label(
            frame_principal,
            text="Pasta de saída: não selecionada",
            foreground="#444444",
            wraplength=840,
            justify="left"
        )
        self.label_pasta_saida.pack(anchor="w", pady=(0, 12), fill="x")

        frame_config = ttk.LabelFrame(frame_principal, text="Configurações")
        frame_config.pack(fill="x", pady=(0, 12))

        frame_tamanho = ttk.Frame(frame_config, padding=10)
        frame_tamanho.pack(fill="x")

        ttk.Label(frame_tamanho, text="Tamanho final:").pack(side="left")

        self.var_tamanho = tk.StringVar(value="1000")
        self.entry_tamanho = ttk.Entry(frame_tamanho, textvariable=self.var_tamanho, width=10)
        self.entry_tamanho.pack(side="left", padx=(8, 4))

        ttk.Label(frame_tamanho, text="x").pack(side="left", padx=2)
        ttk.Label(frame_tamanho, textvariable=self.var_tamanho).pack(side="left", padx=(2, 12))
        ttk.Label(frame_tamanho, text="(recomendado: 1000)").pack(side="left")

        self.progresso = ttk.Progressbar(frame_principal, mode="determinate")
        self.progresso.pack(fill="x", pady=(8, 8))

        self.label_status = ttk.Label(frame_principal, text="Aguardando seleção de imagens.")
        self.label_status.pack(anchor="w", pady=(0, 12))

        frame_rodape = ttk.Frame(frame_principal)
        frame_rodape.pack(fill="x", pady=(8, 0))

        self.btn_processar = ttk.Button(
            frame_rodape,
            text="Processar imagens",
            command=self.iniciar_processamento
        )
        self.btn_processar.pack(side="right")

    def selecionar_imagens(self):
        tipos = [
            ("Imagens", "*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff"),
            ("Todos os arquivos", "*.*")
        ]

        arquivos = filedialog.askopenfilenames(
            title="Selecione as imagens",
            filetypes=tipos
        )

        if arquivos:
            self.arquivos = list(arquivos)
            self.lista_arquivos.delete(0, tk.END)

            for arquivo in self.arquivos:
                self.lista_arquivos.insert(tk.END, arquivo)

            self.label_status.config(text=f"{len(self.arquivos)} imagem(ns) selecionada(s).")

    def selecionar_pasta_saida(self):
        pasta = filedialog.askdirectory(title="Escolha a pasta de saída")

        if pasta:
            self.pasta_saida = pasta
            self.label_pasta_saida.config(text=f"Pasta de saída: {self.pasta_saida}")
            self.label_status.config(text="Pasta de saída selecionada. Agora clique em 'Processar imagens'.")

    def validar_campos(self):
        if not self.arquivos:
            messagebox.showwarning("Atenção", "Selecione pelo menos uma imagem.")
            return False

        if not self.pasta_saida:
            messagebox.showwarning("Atenção", "Escolha a pasta de saída.")
            return False

        try:
            tamanho = int(self.var_tamanho.get())
            if tamanho <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Atenção", "Informe um tamanho final válido.")
            return False

        return True

    def bloquear_interface(self, bloquear=True):
        estado = "disabled" if bloquear else "normal"
        self.btn_selecionar.config(state=estado)
        self.btn_pasta.config(state=estado)
        self.btn_processar.config(state=estado)
        self.entry_tamanho.config(state=estado)

    def iniciar_processamento(self):
        if not self.validar_campos():
            return

        self.bloquear_interface(True)
        self.progresso["value"] = 0
        self.progresso["maximum"] = len(self.arquivos)
        self.label_status.config(text="Processando imagens...")

        thread = threading.Thread(target=self.processar_em_lote, daemon=True)
        thread.start()

    def atualizar_progresso(self, valor, texto):
        self.progresso["value"] = valor
        self.label_status.config(text=texto)

    def finalizar_processamento(self, sucesso, erros):
        self.bloquear_interface(False)

        if sucesso and not erros:
            self.label_status.config(text="Processamento concluído com sucesso.")
            messagebox.showinfo("Concluído", "Todas as imagens foram processadas com sucesso.")
        elif sucesso and erros:
            self.label_status.config(text="Processamento concluído com alguns erros.")
            mensagem = "Algumas imagens foram processadas, mas ocorreram erros:\n\n"
            mensagem += "\n".join(erros[:10])

            if len(erros) > 10:
                mensagem += f"\n... e mais {len(erros) - 10} erro(s)."

            messagebox.showwarning("Concluído com avisos", mensagem)
        else:
            self.label_status.config(text="Nenhuma imagem foi processada.")
            messagebox.showerror("Erro", "Não foi possível processar as imagens.")

    def processar_em_lote(self):
        tamanho_final = int(self.var_tamanho.get())
        erros = []
        sucessos = 0

        for i, caminho in enumerate(self.arquivos, start=1):
            nome = os.path.basename(caminho)

            try:
                processar_uma_imagem(
                    caminho_entrada=caminho,
                    pasta_saida=self.pasta_saida,
                    tamanho_final=tamanho_final
                )
                sucessos += 1
                texto = f"Processando {i}/{len(self.arquivos)}: {nome}"
            except Exception as e:
                erros.append(f"{nome}: {str(e)}")
                texto = f"Erro em {nome}"

            self.root.after(0, self.atualizar_progresso, i, texto)

        self.root.after(0, self.finalizar_processamento, sucessos > 0, erros)


def main():
    root = tk.Tk()

    try:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
    except Exception:
        pass

    AplicacaoPadronizarImagens(root)
    root.mainloop()


if __name__ == "__main__":
    main()