from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

# публичные методы вызываются потребителями библиотеки и через интерфейс
IAuthorizationSource.ping
ApiClient.ping
Client.get_account_manager
