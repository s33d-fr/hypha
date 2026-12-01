"""Garde réseau des sorties du serveur (tests synthétiques, webhooks).

En SaaS, une organisation ne doit pas pouvoir faire sonder par HYPHA le réseau interne d'S33D
(réseaux privés, 127.0.0.1, métadonnées 169.254.x…) : toute adresse non publique est refusée, sauf
si l'auto-hébergé l'autorise (HYPHA_ALLOW_PRIVATE_TARGETS) ou si l'organisation porte le réglage
`allow_private_targets`. Les clients httpx de sortie passent par `guarded_transport` : la connexion
se fait à l'adresse vérifiée, jamais à une nouvelle résolution du nom (un nom qui change d'adresse
entre la vérification et la connexion, rebinding DNS, ne contourne pas la garde).
"""
import asyncio
import contextvars
import ipaddress
import socket
import time
from urllib.parse import urlsplit

import httpcore
import httpx

# Garde d'un client partagé entre organisations (notifications) : l'appelant la pose pour la durée
# d'un envoi (contextvars suit la tâche asyncio). Un client propre à une organisation la fixe.
ALLOW_PRIVATE: contextvars.ContextVar[bool] = contextvars.ContextVar("hypha_allow_private", default=False)


class TargetRefused(Exception):
    pass


def is_public(addr: str) -> bool:
    try:
        ip = ipaddress.ip_address(addr.split("%")[0])
    except ValueError:
        return False
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_global


async def resolve(host: str, port: int | None, allow_private: bool) -> tuple[list[str], float]:
    """Adresses du nom (et durée de résolution en ms) ; lève TargetRefused si une adresse est privée."""
    loop = asyncio.get_running_loop()
    t0 = time.perf_counter()
    infos = await loop.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    dns_ms = (time.perf_counter() - t0) * 1000
    addrs = list(dict.fromkeys(info[4][0] for info in infos))
    if not allow_private:
        for a in addrs:
            if not is_public(a):
                raise TargetRefused(f"adresse non publique refusée : {a}")
    return addrs, dns_ms


async def check_url(url: str, allow_private: bool) -> None:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise TargetRefused("URL http(s) attendue")
    await resolve(parts.hostname, parts.port or (443 if parts.scheme == "https" else 80), allow_private)


class GuardedBackend(httpcore.AsyncNetworkBackend):
    """Pile réseau de httpx : résout le nom, refuse toute adresse non publique, puis se connecte à
    l'adresse vérifiée. Le TLS garde le nom d'origine (SNI et contrôle du certificat)."""

    def __init__(self, allow_private: bool | None = None):
        self.allow_private = allow_private      # None : la garde du contexte (ALLOW_PRIVATE)
        self._inner = httpcore.AnyIOBackend()

    async def connect_tcp(self, host, port, timeout=None, local_address=None, socket_options=None):
        allow = ALLOW_PRIVATE.get() if self.allow_private is None else self.allow_private
        addrs, _ = await resolve(host, port, allow)
        error = None
        for addr in addrs:
            try:
                return await self._inner.connect_tcp(addr, port, timeout=timeout, local_address=local_address,
                                                     socket_options=socket_options)
            except httpcore.ConnectError as e:     # adresse injoignable (IPv6 sans route…) : la suivante
                error = e
        raise error or httpcore.ConnectError(f"aucune adresse pour {host}")

    async def connect_unix_socket(self, path, timeout=None, socket_options=None):
        raise httpcore.ConnectError("socket unix refusée")

    async def sleep(self, seconds: float) -> None:
        await self._inner.sleep(seconds)


def guarded_transport(allow_private: bool | None = None, **kwargs) -> httpx.AsyncHTTPTransport:
    """Transport httpx dont chaque connexion passe par GuardedBackend (kwargs : verify, limits…)."""
    transport = httpx.AsyncHTTPTransport(**kwargs)
    transport._pool._network_backend = GuardedBackend(allow_private)
    return transport
