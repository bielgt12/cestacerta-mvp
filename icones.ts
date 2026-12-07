import { Component, input } from '@angular/core';

export type NomeIcone =
  | 'cesta'
  | 'sair'
  | 'voltar'
  | 'buscar'
  | 'seta'
  | 'ok'
  | 'alerta'
  | 'nuvem'
  | 'wifi'
  | 'semwifi'
  | 'avancar';

/** Ícones SVG decorativos: o significado sempre vem acompanhado de texto. */
@Component({
  selector: 'app-icone',
  template: `
    <svg [attr.width]="tamanho()" [attr.height]="tamanho()" viewBox="0 0 24 24" fill="none"
         stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"
         aria-hidden="true" focusable="false">
      @switch (nome()) {
        @case ('cesta') { <path d="M3 10h18l-2.5 10h-13z" /><path d="M8 10l4-6 4 6" /><path d="M9 14v3M12 14v3M15 14v3" /> }
        @case ('sair') { <path d="M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10" /> }
        @case ('voltar') { <path d="M15 5l-7 7 7 7" /> }
        @case ('buscar') { <circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5L21 21" /> }
        @case ('seta') { <path d="M9 5l7 7-7 7" /> }
        @case ('avancar') { <path d="M5 12h14M13 6l6 6-6 6" /> }
        @case ('ok') { <circle cx="12" cy="12" r="10" /><path d="M7 12.5l3.5 3.5L17 9" /> }
        @case ('alerta') { <path d="M12 3L2 20h20z" /><path d="M12 10v4" /><path d="M12 17v.5" /> }
        @case ('nuvem') { <path d="M7 18h10a4 4 0 0 0 .5-8 6 6 0 0 0-11.4 1.5A3.3 3.3 0 0 0 7 18z" /> }
        @case ('wifi') { <path d="M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0" /><path d="M12 19.5v.1" /> }
        @case ('semwifi') { <path d="M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0" /><path d="M3 3l18 18" /> }
      }
    </svg>
  `,
  styles: `:host { display: inline-flex; flex-shrink: 0; }`,
})
export class Icone {
  readonly nome = input.required<NomeIcone>();
  readonly tamanho = input(24);
}
