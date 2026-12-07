import { Component, OnInit, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';

import { ApiService } from './nucleo/api.service';
import { OfflineService } from './nucleo/offline.service';
import { SessaoService } from './nucleo/sessao.service';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  template: `<router-outlet />`,
})
export class App implements OnInit {
  private readonly api = inject(ApiService);
  private readonly offline = inject(OfflineService);
  private readonly sessao = inject(SessaoService);

  ngOnInit(): void {
    // "Acorda" a API do plano gratuito e atualiza os dados do celular ao abrir o app.
    void this.api.acordarServidor().catch(() => undefined);
    if (this.sessao.token() && navigator.onLine) {
      void this.offline.baixarFamilias().catch(() => undefined);
      void this.offline.enviarPendentes();
    }
  }
}
