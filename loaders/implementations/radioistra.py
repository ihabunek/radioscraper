from aiohttp.client import ClientSession
from bs4 import BeautifulSoup

from loaders.implementations.common import timestamp_ms


async def load(session: ClientSession):
    # The station's own stream does not contain metadata, so read the playlist
    # from radios.hr. Without the timestamp a days old cached page is returned.
    response = await session.get("https://radios.hr/istra/", params={"_": timestamp_ms()})
    response.raise_for_status()
    contents = await response.text()

    playlist = BeautifulSoup(contents, "html.parser").select_one("[data-playlist]")
    if not playlist:
        raise Exception("playlist not found in page")

    song = playlist.select_one("[data-playlist-current-song]")
    if not song:
        return None

    artist = song.select_one(".playlist__artist-name")
    title = song.select_one(".playlist__song-name")
    if not artist or not title:
        return None

    artist = artist.get_text(strip=True)
    title = title.get_text(strip=True)

    if artist and title:
        return artist, title
