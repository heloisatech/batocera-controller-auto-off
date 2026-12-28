<div align="center">

# 🎮 Controller Auto Power Off

### Desconexão automática de controles Bluetooth para Batocera

![Versão](https://img.shields.io/badge/Vers%C3%A3o-2.1-8B5CF6?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Bluetooth](https://img.shields.io/badge/Bluetooth-Compat%C3%ADvel-0082FC?style=for-the-badge&logo=bluetooth&logoColor=white)

---

Um serviço leve executado em segundo plano que desconecta controles Bluetooth inativos, ajudando os controles compatíveis a economizar bateria.

[Instalação](#-instalação) · [Configuração](#%EF%B8%8F-configuração) · [Teste](#-teste-rápido) · [Solução de problemas](#%EF%B8%8F-solução-de-problemas)

</div>

---

## ✨ Recursos

- 🎮 Detecta automaticamente controles Bluetooth.
- ⏱️ Monitora a inatividade de cada controle individualmente.
- 🕹️ Detecta botões, direcionais, gatilhos e alavancas analógicas.
- 🛡️ Filtra pequenos movimentos das alavancas analógicas e evita a desconexão enquanto os comandos reconhecidos permanecem acionados.
- 🔄 Detecta novamente os controles quando são reconectados.
- ⚙️ Inicia automaticamente utilizando o sistema nativo de serviços do Batocera.
- 📋 Disponibiliza um log de diagnóstico de fácil leitura.
- 🪶 Utiliza apenas a biblioteca padrão do Python, sem pacotes adicionais.
- 🔧 Mantém o `custom.sh` e os comandos existentes do RetroFlag intactos.

---

## 🔍 Como funciona

O script monitora a interface principal de joystick do Linux, `/dev/input/js*`, ao invés de ler todas as interfaces de entrada. Isso evita que eventos contínuos de sensores de movimento ou do touchpad, provenientes de interfaces separadas, interfiram no temporizador de inatividade.

| Etapa | Ação |
|:---:|---|
| 🟦 Detectar | Identifica os controles Bluetooth e seus endereços MAC. |
| 🟩 Monitorar | Reinicia o temporizador de inatividade quando uma entrada significativa é detectada. |
| 🟨 Aguardar | Ignora pequenos desvios dos analógicos (drift) e contabiliza o tempo de inatividade. |
| 🟥 Desconectar | Desconecta apenas o controle inativo quando o tempo limite é atingido. |

O Batocera utiliza o comando Bluetooth existente para desconectar o controle selecionado:

```bash
bluetoothctl disconnect <CONTROLLER_MAC>
```

Um controle compatível pode então entrar em modo de suspensão ou desligar automaticamente, dependendo de seu firmware.

---

## 📦 Requisitos

| Componente | Requisito |
|---|---|
| Sistema operacional | Desenvolvido para Batocera v41 e versões posteriores |
| Plataforma | Raspberry Pi e outras plataformas compatíveis com o Batocera |
| Controle | Controle Bluetooth reconhecido como joystick pelo Linux |
| Ferramentas do sistema | `python3`, `bluetoothctl`, `batocera-services` |

O projeto foi desenvolvido tendo como referência o DualShock 4 no Batocera. A compatibilidade com outros controles e configurações de hardware pode variar.

---

## 🚀 Instalação

### 1. Baixe o projeto

Baixe os arquivos do projeto no repositório utilizando **Code → Download ZIP** ou baixe uma versão publicada, caso esteja disponível.

Extraia o arquivo ZIP no seu computador.

### 2. Crie o diretório do projeto

Conecte-se ao Batocera via SSH e execute:

```bash
mkdir -p /userdata/system/controller-auto-off
```

Copie os dois arquivos do projeto para esse diretório utilizando o método de transferência de arquivos de sua preferência.

Sua pasta deve ficar assim:

```text
/userdata/system/
└── controller-auto-off/
    ├── install.sh
    ├── controller-auto-off.py
```

### 3. Defina outro tempo limite

Para utilizar **5 minutos (300 segundos)**, execute:

```bash
sed -i 's/^IDLE_TIMEOUT = .*/IDLE_TIMEOUT = 300/' /userdata/system/controller-auto-off/controller-auto-off.py
```

### 4. Execute o instalador

```bash
cd /userdata/system/controller-auto-off
chmod +x install.sh
./install.sh
reboot
```

O instalador registra o serviço `ControllerAutoOff`, que inicia automaticamente durante a inicialização do Batocera.

---

## ⚙️ Configuração

Abra o arquivo `controller-auto-off.py` e localize a seguinte configuração:

```python
IDLE_TIMEOUT = 180  # Tempo limite de inatividade em segundos
```

Escolha o tempo limite mais adequado à sua configuração:

| Inatividade | Valor |
|---|---:|
| 30 segundos — teste | `30` |
| 1 minuto | `60` |
| **3 minutos — recomendado** | **`180`** |
| 5 minutos | `300` |
| 10 minutos | `600` |
| 15 minutos | `900` |

Após alterar o tempo limite, reinicie o serviço:

```bash
batocera-services stop ControllerAutoOff
sleep 2
batocera-services start ControllerAutoOff
```

Sua configuração salva é mantida após reiniciar o Batocera.

---

## 🧪 Teste rápido

Você pode testar temporariamente um tempo limite de 30 segundos sem alterar sua configuração salva.

Primeiro, interrompa o serviço em segundo plano:

```bash
batocera-services stop ControllerAutoOff
sleep 2
```

Inicie o script manualmente:

```bash
python3 -u /userdata/system/controller-auto-off/controller-auto-off.py --timeout 30
```

Deixe o controle conectado sem utilizá-lo por 30 segundos. Observe no terminal o temporizador de inatividade e o resultado da desconexão Bluetooth.

Pressione **Ctrl+C** para interromper o teste e, em seguida, restabeleça o monitoramento automático:

```bash
batocera-services start ControllerAutoOff
```

---

## 📊 Monitoramento

Visualize o log do serviço em tempo real:

```bash
tail -f /userdata/system/controller-auto-off/service.log
```

Exemplo de log (endereço do controle apresentado apenas para fins ilustrativos):

```text
[INFO] Controller Auto Power Off v2.1 | Developer: Heloisa Lima
[INFO] Idle timeout: 180 seconds | Waiting for Bluetooth joysticks
[INFO] Detected: Wireless Controller | AA:BB:CC:DD:EE:FF | /dev/input/js0
[INFO] AA:BB:CC:DD:EE:FF | Idle: 180/180 s
[INFO] Disconnecting AA:BB:CC:DD:EE:FF
[OK] Disconnection successful
```

| Identificador do log | Significado |
|:---|:---|
| 🟦 `[INFO]` | Monitoramento normal ou atividade do controle. |
| 🟩 `[OK]` | Desconexão Bluetooth realizada com sucesso. |
| 🟨 `[WARN]` | Um dispositivo ou uma operação Bluetooth requer atenção. |

Pressione **Ctrl+C** para fechar a visualização do log sem interromper o serviço.

---

## 🛠️ Solução de problemas

<details>
<summary><strong>O controle não é detectado</strong></summary>

Certifique-se de que o controle esteja pareado e conectado via Bluetooth. Verifique se existe um dispositivo de joystick no Linux:

```bash
ls -l /dev/input/js*
bluetoothctl devices Connected
```

Se não existir um nó de dispositivo de joystick, o controle não é compatível com este método de monitoramento.

</details>

<details>
<summary><strong>O serviço não inicia automaticamente</strong></summary>

Certifique-se de que o serviço esteja habilitado e inicie-o manualmente:

```bash
batocera-services enable ControllerAutoOff
batocera-services start ControllerAutoOff
```

Em seguida, verifique o log:

```bash
cat /userdata/system/controller-auto-off/service.log
```

Verifique se existem comandos antigos de inicialização de controles no `custom.sh`; não remova comandos do RetroFlag que não estejam relacionados.

</details>

<details>
<summary><strong>O temporizador de inatividade não avança</strong></summary>

Verifique se algum botão, analógico ou gatilho permanece acionado. O log pode exibir `Input held`. Alguns controles apresentam desvios nos analógicos (drift); pode ser necessário ajustar a zona morta.

```python
DEADZONE = 4500
```

Aumentar esse valor reduz a sensibilidade a pequenos movimentos. Teste cuidadosamente para garantir que os comandos intencionais continuem sendo detectados.

</details>

<details>
<summary><strong>O controle é desconectado, mas não desliga</strong></summary>

O script solicita a desconexão Bluetooth, e não um comando universal de desligamento físico. A entrada do controle em modo de suspensão ou seu desligamento depende do firmware.

</details>

---

## 🗑️ Desinstalação

Interrompa e desabilite o serviço e, em seguida, remova seu registro:

```bash
batocera-services stop ControllerAutoOff
batocera-services disable ControllerAutoOff
rm -f /userdata/system/services/ControllerAutoOff
```

---

## ⚠️ Limitações

- Apenas controles Bluetooth; controles USB com fio e receptores sem fio de 2,4 GHz não são compatíveis.
- O desligamento físico depende do controle.
- As interfaces separadas dos sensores de movimento e do touchpad não são monitoradas intencionalmente.
- A compatibilidade do hardware e da versão do Batocera deve ser verificada em cada configuração de destino.

---

## 👩‍💻 Desenvolvedora

**Heloisa Lima**

Controller Auto Power Off — **v2.1**

Desenvolvido para proporcionar uma experiência com jogos retrô mais simples e eficiente.

---

<div align="center">

Feito para a comunidade Batocera. 🎮

</div>

