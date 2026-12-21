# Zfour Motion v2 • 26 exercícios
[Ver demonstração](preview.mp4) · [Catálogo JSON](exercises.json)

<img src="posters/push_up.jpg" width="30%" alt="Flexão"> <img src="posters/glute_bridge.jpg" width="30%" alt="Ponte"> <img src="posters/squat.jpg" width="30%" alt="Agachamento">


Fundo marfim (#F9F8F5 antes da compressão), iluminação suave e colchonete em exercícios selecionados. A câmera tem enquadramento fixo para cada exercício. A orientação horizontal é espelhada em relação à v1.

Abra index.html após extrair o ZIP. A galeria funciona offline, com busca em dois idiomas, filtros por grupo e controle de velocidade. Zfour-Galeria-v2.html é a versão independente, com os arquivos incorporados.

## Integração
Para o app, copie exercises.json, videos/ e posters/ mantendo os caminhos relativos. Use id como chave estável. A pasta videos/ contém MP4 H.264 540 × 540, yuv420p, 30 fps, sem áudio, com faststart. Carregue a capa primeiro e reproduza apenas o vídeo ativo. Exemplo para Web, com a URL absoluta do catálogo e um elemento video.

```js
async function selectExercise(url, id, player) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(String(response.status))
  const item = (await response.json()).find(x => x.id === id)
  if (!item) throw new Error('Exercício desconhecido')
  Object.assign(player, {controls:true, loop:true, muted:true, playsInline:true,
    poster:new URL(item.poster, response.url).href,
    src:new URL(item.video, response.url).href})
  return item.name['pt-BR']
}
```

duration mede o loop em segundos, sem prescrever a duração de uma série. mode distingue repetições, alternância e isometria. run_km é uma passada cíclica. O app controla distância, tempo e contagem. As mídias independem de API e não utilizam arquivos do MoveKit.

## Gerar localmente
Linux com Python 3.10 ou superior, g++, FFmpeg com libx264 e ffprobe. Execute tudo na raiz extraída.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
g++ -std=c++17 -shared -fPIC -O3 -ffast-math studio.cpp -o studio.so
python render.py
python validate.py
python export.py
```

Para regenerar só um subconjunto, use por exemplo `python render.py squat rowing`. Valide e exporte novamente. A saída fica em dist/. A geração usa cinco processos. Reduza o número em render.py em máquinas menores.

## Adicionar um movimento
1. Defina uma função em movements.py recebendo t de 0 a 1 e devolvendo um Athlete. X é a frente, Y a altura e Z a lateral, em metros. view fixa a câmera. wave(t) completa uma repetição. Posicione pés e mãos com leg e arm para resolver as articulações ou forneça joelhos e cotovelos explícitos.
2. Registre a função em moves com um id novo. Para criar uma variação, reutilize as funções existentes. Exemplo de um banco mais baixo, sem alterar o original.

```python
# movements.py, após o registro dos demais
moves['low_incline_push_up'] = lambda t: press_floor(t, .28)
# catalog.py, dentro de specs
# 'low_incline_push_up': ('Flexão em banco baixo', 'Low incline push-up', 'bench', 'bodyweight', 'rep', 3, .24),
```

3. Ajuste o banco no eixo X para o novo apoio. Cadastre os metadados em specs antes de renderizar. Verifique poses com `python check.py 26 27 0 .25 .5 .75` para o 27º item em moves. Veja /tmp/poses.jpg.
4. Gere o vídeo, valide e revise os apoios, a simetria, o enquadramento e a técnica. A comparação de t=0 com t=1 ocorre antes da compressão. O quadro repetido é omitido no MP4 para evitar uma pausa no loop.

## Projeto
athlete.py mantém as proporções, rosto, roupa e tênis. equipment.py contém os acessórios. geometry.py resolve a cinemática e se comunica com o renderizador 3D de CPU studio.cpp. O modelo é procedural, sem dependência de FBX ou Blender.

## Limites e publicação
Protótipos para revisão técnica com profissional de educação física. Mãos, articulações e contatos são simplificados. Corrida, caminhadas e trenó representam deslocamento em espaço fixo. No sled_pull, mãos e marcas da corda se movem e o trenó permanece em posição. O burpee inclui retorno ao ponto inicial. Os testes de vídeo não certificam biomecânica. Antes de publicar, escolha explicitamente licenças de código e de mídia para os colaboradores.
