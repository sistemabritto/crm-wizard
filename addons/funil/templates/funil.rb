# britto-wizard · add-on "funil" para o evo-britto-crm (servicos, infoprodutos, quem vende pelo WhatsApp).
# Roda dentro do container do CRM:  bundle exec rails runner /tmp/template.rb
# Idempotente: procura pelo nome antes de criar; nada é apagado nem sobrescrito.
# As 9 fases da conversa do workshop viram etapas: 1 a 6 no Comercial (chip de prospecção e SDR),
# 7 a 9 no Pós-venda. Parâmetros por variável de ambiente (o wizard passa):
#   BRITTO_ORG_NAME, BRITTO_WHATSAPP (só dígitos, com DDI), BRITTO_SCHEDULING_URLS (vírgula),
#   BRITTO_DRY_RUN=1 (cria tudo numa transação e desfaz no fim: só valida).

ORG = ENV.fetch('BRITTO_ORG_NAME', 'Meu Negócio').strip
WHATSAPP = ENV.fetch('BRITTO_WHATSAPP', '').gsub(/\D/, '')
SCHEDULING = ENV.fetch('BRITTO_SCHEDULING_URLS', '').strip
DRY = ENV['BRITTO_DRY_RUN'] == '1'

author = User.where(type: 'SuperAdmin').order(:created_at).first || User.order(:created_at).first
abort('Crie a primeira conta no CRM antes de aplicar o template.') unless author

PIPELINES = [
  {
    name: 'Comercial',
    description: 'Fases 1 a 6 da conversa: do primeiro contato ao fechamento (chip de prospecção e agente SDR).',
    stages: [
      ['1 · Primeiro contato', '#94A3B8', :active, 'Chegou pelo anúncio ou recebeu o primeiro contato ativo (só API oficial e opt-in)'],
      ['2 · Apresentar o produto', '#60A5FA', :active, 'O SDR entendeu a necessidade e ligou a UM serviço da oferta'],
      ['3 · Estimular a decisão', '#3B82F6', :active, 'Só prazo e estoque reais: urgência inventada queima a confiança'],
      ['4 · Quebrar objeções', '#8B5CF6', :active, 'Preço, tempo, confiança: resposta objetiva, sem desconto fora da oferta'],
      ['5 · Retomar sem pressão', '#F59E0B', :active, 'Sumiu no meio: uma retomada leve, com aprovação humana fora da janela de 24 h'],
      ['6 · Fechar a venda', '#EC4899', :active, 'Preço, forma de pagamento e link enviados uma vez'],
      ['Ganho', '#10B981', :completed, 'Pagou ou assinou: vai para o Pós-venda'],
      ['Perdido', '#9CA3AF', :cancelled, 'Desistiu, sem retorno ou fora do que você atende']
    ]
  },
  {
    name: 'Pós-venda',
    description: 'Fases 7 a 9 da conversa: complementar, carrinho abandonado e recompra (agente de pós-venda).',
    stages: [
      ['Novo cliente', '#94A3B8', :active, 'Veio do Comercial: agradecer e dizer o próximo passo'],
      ['7 · Oferecer o complementar', '#60A5FA', :active, 'Entre 15 e 30 dias, o complemento que combina com o que comprou'],
      ['8 · Recuperar venda abandonada', '#F97316', :active, 'Carrinho ou checkout pela metade: no máximo 2 mensagens'],
      ['9 · Estimular a recompra', '#8B5CF6', :active, 'Antes do fim do intervalo de recompra'],
      ['Cliente recorrente', '#10B981', :completed, 'Comprou de novo'],
      ['Pediu para parar', '#9CA3AF', :cancelled, 'Opt-out: nenhuma mensagem ativa']
    ]
  }
].freeze

LABELS = [
  ['chip-prospeccao', 'Conversa do chip de prospecção (API oficial, só com opt-in)', '#0EA5E9'],
  ['chip-comercial', 'Conversa do chip comercial (agente SDR)', '#3B82F6'],
  ['chip-pos-venda', 'Conversa do chip de pós-venda', '#8B5CF6'],
  ['lead-quente', 'Precisa, tem prazo e quer saber como contratar', '#DC2626'],
  ['lead-morno', 'Tem interesse, sem prazo', '#F59E0B'],
  ['lead-frio', 'Curiosidade ou fora do que você atende', '#64748B'],
  ['aguardando-retorno', 'Aguardando resposta do contato', '#FBBF24'],
  ['bot-pausado', 'Atendimento humano assumiu; a IA não responde até remover a etiqueta', '#1F93FF'],
  ['prioridade-humano', 'Precisa de uma pessoa agora', '#B91C1C'],
  ['equipe', 'Contato interno (agentes não respondem e fica fora do funil)', '#0F172A'],
  ['opt-out', 'Pediu para não receber mensagens', '#991B1B'],
  ['origem-meta', 'Veio de anúncio do Meta (Facebook/Instagram)', '#1877F2'],
  ['origem-google', 'Veio de anúncio do Google', '#34A853'],
  ['origem-site', 'Veio do botão de WhatsApp do site', '#0F766E'],
  ['origem-instagram', 'Veio do Instagram orgânico (bio, stories, DM)', '#C13584'],
  ['origem-indicacao', 'Veio por indicação de cliente', '#16A34A']
].freeze

ATTRIBUTES = [
  ['Serviço de interesse', 'servico_interesse', :text, []],
  ['Para quando precisa', 'prazo_necessidade', :text, []],
  ['Quem decide', 'decisor', :text, []],
  ['Temperatura', 'temperatura', :list, %w[quente morno frio]],
  ['Última compra (data)', 'ultima_compra', :date, []],
  ['Intervalo de recompra (dias)', 'intervalo_recompra_dias', :number, []],
  ['Aceitou receber mensagens (data/hora)', 'optin_em', :datetime, []],
  ['Não contatar (opt-out)', 'nao_contatar', :checkbox, []]
].freeze

created = Hash.new(0)

ActiveRecord::Base.transaction do
  PIPELINES.each do |pd|
    pipeline = Pipeline.find_by(name: pd[:name])
    unless pipeline
      pipeline = Pipeline.create!(name: pd[:name], description: pd[:description], created_by_id: author.id,
                                  pipeline_type: 'custom', visibility: :public, is_active: true)
      created[:pipelines] += 1
    end
    pd[:stages].each do |(name, color, type, desc)|
      next if pipeline.pipeline_stages.exists?(name: name)

      # Pipeline que já existia (criado à mão ou ao vivo no workshop): as etapas novas entram no fim, sem colidir posição.
      position = (pipeline.pipeline_stages.maximum(:position) || 0) + 1
      pipeline.pipeline_stages.create!(name: name, color: color, stage_type: type, position: position,
                                       automation_rules: desc.present? ? { 'description' => desc } : {})
      created[:stages] += 1
    end
  end

  LABELS.each do |title, description, color|
    next if Label.exists?(title: title)

    Label.create!(title: title, description: description, color: color, show_on_sidebar: true)
    created[:labels] += 1
  end

  ATTRIBUTES.each do |display, key, type, values|
    next if CustomAttributeDefinition.exists?(attribute_key: key, attribute_model: :contact_attribute)

    CustomAttributeDefinition.create!(attribute_display_name: display, attribute_description: display, attribute_key: key,
                                      attribute_display_type: type, attribute_model: :contact_attribute,
                                      attribute_values: values)
    created[:attributes] += 1
  end

  label_id = ->(title) { Label.find_by(title: title)&.id }
  macros = [
    ['Assumir atendimento', [
      { 'action_name' => 'add_label', 'action_params' => [label_id.call('bot-pausado')] },
      { 'action_name' => 'add_private_note',
        'action_params' => ['Atendimento humano assumiu. Remova a etiqueta bot-pausado para devolver a conversa à IA.'] }
    ]],
    ['Encerrar atendimento', [
      { 'action_name' => 'send_message',
        'action_params' => ["Obrigado pelo contato! Se precisar de algo mais, é só chamar por aqui. Equipe #{ORG}."] },
      { 'action_name' => 'resolve_conversation', 'action_params' => [] }
    ]]
  ]
  macros.each do |name, actions|
    next if Macro.exists?(name: name)

    Macro.create!(name: name, visibility: :global, created_by_id: author.id, updated_by_id: author.id, actions: actions)
    created[:macros] += 1
  end

  unless AutomationRule.exists?(name: 'Opt-out · Sair/Parar')
    AutomationRule.create!(
      name: 'Opt-out · Sair/Parar',
      description: 'Contato pediu para parar: marca "não contatar" e aplica a etiqueta opt-out.',
      event_name: 'message_created', active: true, mode: 'simple',
      conditions: [
        { 'values' => ['0'], 'attribute_key' => 'message_type', 'query_operator' => 'AND', 'filter_operator' => 'equal_to' },
        { 'values' => %w[sair Sair SAIR parar Parar PARAR pare Pare stop] + ['cancelar avisos'],
          'attribute_key' => 'content', 'filter_operator' => 'equal_to' }
      ],
      actions: [
        { 'action_name' => 'update_custom_attribute',
          'action_params' => [{ 'custom_attribute_key' => 'nao_contatar', 'custom_attribute_model' => 'contact_attribute',
                                'custom_attribute_value' => 'true' }] },
        { 'action_name' => 'add_label', 'action_params' => ['opt-out'] }
      ]
    )
    created[:automations] += 1
  end

  # Funil de tráfego: quais etapas contam como reunião e contrato; número do WhatsApp; links de agenda.
  if defined?(Tracking::Config)
    stage = ->(pipe, name) { Pipeline.find_by(name: pipe)&.pipeline_stages&.find_by(name: name)&.id }
    {
      'TRACKING_STAGE_MEETING_IDS' => [stage.call('Comercial', '6 · Fechar a venda')],
      'TRACKING_STAGE_CONTRACT_IDS' => [stage.call('Comercial', 'Ganho'), stage.call('Pós-venda', 'Novo cliente')]
    }.each do |key, ids|
      next if GlobalConfigService.load(key, nil).present?

      GlobalConfig.set(key, ids.compact.join(','))
      created[:tracking] += 1
    end
    if WHATSAPP.present? && GlobalConfigService.load('TRACKING_WHATSAPP_NUMBER', nil).blank?
      GlobalConfig.set('TRACKING_WHATSAPP_NUMBER', WHATSAPP)
      created[:tracking] += 1
    end
    if SCHEDULING.present? && GlobalConfigService.load('TRACKING_SCHEDULING_URLS', nil).blank?
      GlobalConfig.set('TRACKING_SCHEDULING_URLS', SCHEDULING)
      created[:tracking] += 1
    end
  end

  if DRY
    puts "DRY-RUN ok (nada gravado): #{created.to_h}"
    raise ActiveRecord::Rollback
  end
end

unless DRY
  GlobalConfig.clear_cache if GlobalConfig.respond_to?(:clear_cache)
  puts "Add-on funil aplicado: #{created.to_h} (itens já existentes foram mantidos)"
end
