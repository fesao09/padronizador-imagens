# 🖼️ Padronizador de Imagens 1000x1000

Aplicação em Python com interface gráfica para padronizar imagens de produtos automaticamente.

Ideal para e-commerce, marketplaces (Mercado Livre, Amazon, Shopee, etc.) e catálogos.

---

## 🚀 Funcionalidades

* Seleção de múltiplas imagens
* Conversão automática para **1000x1000**
* Exportação em **JPEG**
* Aplicação de **fundo branco**
* Centralização automática do produto
* Redimensionamento **sem distorção**
* Correção de rotação (EXIF)
* Remoção automática de bordas vazias
* Interface simples e rápida (Tkinter)

---

## 📸 Antes e Depois

| Antes                              | Depois                       |
| ---------------------------------- | ---------------------------- |
| Imagem em qualquer formato/tamanho | Imagem padronizada 1000x1000 |
| Fundo variável                     | Fundo branco                 |
| Produto desalinhado                | Produto centralizado         |

---

## 🛠️ Tecnologias utilizadas

* Python 3
* Tkinter (interface gráfica)
* Pillow (manipulação de imagens)

---

## 📦 Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/padronizador-imagens.git
cd padronizador-imagens
```

### 2. Instale as dependências

```bash
pip install pillow
```

---

## ▶️ Como usar

```bash
python padronizar_imagens.py
```

### Passo a passo:

1. Clique em **Selecionar imagens**
2. Escolha todas as imagens desejadas
3. Clique em **Escolher pasta de saída**
4. Clique em **Processar imagens**

---

## ⚙️ Regras de processamento

* ❌ **Não distorce a imagem**
* ❌ **Não estica o produto**
* ✅ Mantém proporção original
* ✅ Ajusta automaticamente dentro de 1000x1000
* ✅ Centraliza o produto
* ✅ Preenche com fundo branco

---

## 📁 Formatos suportados

Entrada:

* PNG
* JPG / JPEG
* WEBP
* BMP
* TIFF

Saída:

* JPG (JPEG)

---

## 📌 Estrutura do projeto

```
padronizador-imagens/
│
├── padronizar_imagens.py
├── README.md
```

---

## 💡 Casos de uso

* Padronização de imagens para marketplaces
* Upload em massa de produtos
* Catálogos de e-commerce
* ERP / integração (AnyMarket, VTEX, etc.)

---

## ⚠️ Observações

* Imagens com fundo muito complexo podem não ter recorte perfeito automático
* Para melhores resultados, use imagens com fundo branco ou transparente
* O algoritmo tenta remover bordas vazias automaticamente

---

## 🔮 Melhorias futuras

* Drag & Drop de imagens
* Geração de executável (.exe)
* Processamento em subpastas
* Ajuste de qualidade do JPEG via interface
* Log de processamento

---

## 👨‍💻 Autor

Felipe Gonçalves

---

## ⭐ Contribuição

Sinta-se à vontade para abrir issues ou pull requests.

---

## 📄 Licença

Este projeto está sob a licença MIT.
