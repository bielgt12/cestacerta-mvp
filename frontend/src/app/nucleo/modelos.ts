export type Perfil = 'voluntaria' | 'administradora';

export interface Sessao {
  access_token: string;
  token_type: string;
  nome: string;
  perfil: Perfil;
  expira_em: string;
}

export interface FamiliaResumo {
  id_familia: number;
  nome_responsavel: string;
  cpf_mascarado: string | null;
  nis_mascarado?: string | null;
  situacao: 'ativa' | 'inativa';
  total_membros: number;
  endereco: string;
  recebeu_no_mes: boolean;
  data_ultima_entrega: string | null;
  hora_ultima_entrega?: string | null;
  registrada_por?: string | null;
}

export interface Membro {
  id_membro: number;
  nome: string;
  data_nascimento: string;
  parentesco: 'responsavel' | 'conjuge' | 'filho' | 'outro';
}

export interface FamiliaFicha extends FamiliaResumo {
  membros: Membro[];
}

/** Dados mínimos guardados no celular para a busca sem internet. */
export interface FamiliaLocal extends FamiliaResumo {
  cpf_resumo: string | null;
  nis_resumo: string | null;
}

export interface NovaEntrega {
  id_familia: number;
  data_entrega?: string;
  inicio_atendimento?: string | null;
  origem_registro?: 'online' | 'offline';
}

export interface EntregaRegistrada {
  id_entrega: number;
  id_familia: number;
  nome_responsavel: string;
  data_entrega: string;
  hora_entrega: string;
  mes_referencia: string;
  origem_registro: 'online' | 'offline';
  registrada_por: string;
}

export interface ErroDuplicidade {
  mensagem: string;
  data_entrega_anterior: string;
  hora_entrega_anterior: string;
  registrada_por: string;
}

export type Resultado =
  | { tipo: 'sucesso'; idFamilia: number; nome: string; mes: string; data: string; hora: string; por: string }
  | { tipo: 'duplicidade'; idFamilia: number; nome: string; mes: string; dataAnterior: string; horaAnterior: string; por: string; tentativa: string }
  | { tipo: 'offline'; idFamilia: number; nome: string; data: string; hora: string }
  | { tipo: 'erro'; idFamilia: number; nome: string; mensagem: string };
