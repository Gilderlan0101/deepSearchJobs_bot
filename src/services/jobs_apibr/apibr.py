from datetime import datetime
from typing import Any, Dict, Optional

import requests


class ApiBr:

    """Apibr: projeto brasileiro que agrupa vagas para desenvolvedores a partir de issues de vários ]
    repositórios e expõe via API.
    util se quiser integrar vagas publicadas como dados estruturados.
    """

    BASE_URL = 'https://apibr.com/vagas/api/v2/authors'

    def __init__(
        self,
        page: int = 1,
        per_page: int = 10,
        organizations: str = 'backend-br',
    ) -> None:

        self.params = {
            'page': page,
            'per_page': per_page,
            'organizations': organizations,
        }

    def _request(self) -> requests.Response:
        return requests.get(
            self.BASE_URL,
            params=self.params,
            timeout=10,
            headers={'User-Agent': 'deepSearchJobs/1.0'},
        )

    def status(self) -> Dict[str, Any]:
        try:
            response = self._request()
            response.raise_for_status()

            return {
                'status': response.status_code,
                'message': 'API is running',
                'flag': True,
            }

        except requests.exceptions.RequestException as e:
            return {
                'status': None,
                'message': str(e),
                'flag': False,
            }


class Services(ApiBr):
    def github(self, MAX_RESULTS: Optional[int] = 10) -> Dict[str, Any]:

        """
        Lista 10 vagas ou mais dependendo da configuração
        """

        saved_services = []
        status = self.status()

        if not status['flag']:
            return status

        response = self._request()

        for service in response.json():

            # Formata data
            raw_date = service.get('lastIssue_at')
            parsed_date = None
            if raw_date:
                parsed_date = datetime.strptime(raw_date, '%Y-%m-%dT%H:%M:%SZ')

            # Buscar todas as  informaçoes relevantes
            more_info = None
            description = service.get('repositories', None)

            more_info = (
                description
                if isinstance(description, list) and description
                else None
            )

            # Verificar se o Objeto é uma lista
            if isinstance(description, list) and description:
                # Pegar apenas o Objeto dicionario
                first_repo = description[0]

                author = first_repo.get('name')
                info_job = first_repo.get('description')

                saved_services.append(
                    {
                        'id': service.get('id', None),
                        'by': service.get('login', None),
                        'url': service.get('url', None),
                        'avatar_url': service.get('avatar_url', None),
                        'lastIssue_at': parsed_date,
                        'description': {
                            'author': author,
                            'info_job': info_job,
                        },
                    }
                )


            # Add um limite de seguraçã
            total_services = len(saved_services)
            if total_services > MAX_RESULTS:
                return saved_services[:MAX_RESULTS]
        return saved_services


# conections = ApiBr()
# print(conections.status())
# print('====================================================')
# test = Services()
# print(test.all_services())
