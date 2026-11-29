import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.request import Request
from calibre_plugins.github_plugin_updater import core, gitea

REPO = 'https://git.example.test/sam/plugins'

class GiteaTests(unittest.TestCase):
    def test_source_normalization_and_identity(self):
        self.assertEqual(core.repository(REPO + '.git'), REPO)
        self.assertEqual(core.repository(REPO + '/releases/tag/v1'), REPO)
        self.assertEqual(core.source_id(REPO), 'gitea:' + REPO)
        self.assertEqual(core.source_url('SamLaio/calibreMetadatImplode'),
                         'https://github.com/SamLaio/calibreMetadatImplode')
        for bad in ['http://git.example.test/sam/plugins',
                    'https://secret@git.example.test/sam/plugins',
                    'https://git.example.test/sam/%2e%2e',
                    'https://api.github.com/sam/plugins']:
            with self.assertRaises(ValueError): core.repository(bad)

    def test_auth_is_host_bound_and_removed_on_redirect(self):
        opener = MagicMock()
        response = opener.open.return_value.__enter__.return_value
        url = 'https://git.example.test/api/v1/repos/sam/plugins/releases/latest'
        response.url = url
        response.read.return_value = b'{}'
        with patch.object(gitea, 'build_opener', return_value=opener) as factory:
            core.API_TOKEN = 'github_secret'
            gitea.fetch(url, 100, REPO, 'gitea_secret')
            request = opener.open.call_args.args[0]
            self.assertEqual(request.get_header('Authorization'), 'token gitea_secret')
            handler = factory.call_args.args[0]
            redirected = handler.redirect_request(request, None, 302, 'Found', {},
                           REPO + '/releases/download/v1/tool.zip')
            self.assertIsNone(redirected.get_header('Authorization'))
            with self.assertRaises(ValueError):
                handler.redirect_request(request, None, 302, 'Found', {},
                                         'https://evil.example.test/tool.zip')
            gitea.fetch(url, 100, REPO)
            self.assertIsNone(opener.open.call_args.args[0].get_header('Authorization'))

    def test_attachment_bound_to_repository(self):
        valid = REPO + '/releases/download/v1/tool.zip'
        self.assertEqual(core.release_asset_url(REPO, {'browser_download_url': valid}), valid)
        for bad in [valid.replace('/sam/plugins/', '/other/plugins/'),
                    valid.replace('git.example.test', 'evil.example.test'),
                    REPO + '/releases/download/../../other/tool.zip']:
            with self.assertRaises(ValueError):
                core.release_asset_url(REPO, {'browser_download_url': bad})

    def test_gitea_manifest_uses_provider_api_and_keeps_package_identity(self):
        identity_source = 'github:samlaio/calibremetadatimplode'
        entry = dict(id='sam.tool', name='Tool', asset='tool.zip', version=[1, 0],
                     minimum_calibre_version=[9, 19, 0], supported_platforms=['windows'],
                     sha256='a'*64, package_sha256='b'*64, size=100)
        manifest = dict(format=core.FORMAT, schema=1, source=core.source_id(REPO),
                        identity_source=identity_source, plugins=[entry])
        release = dict(tag_name='v1', draft=False, prerelease=False, assets=[
            dict(name='plugins.json', size=200, browser_download_url=REPO+'/releases/download/v1/plugins.json'),
            dict(name='tool.zip', size=100, browser_download_url=REPO+'/releases/download/v1/tool.zip')])
        urls=[]
        def get(url, limit):
            urls.append(url)
            return json.dumps(manifest if url.endswith('plugins.json') else release).encode()
        rows=core.release_entries(REPO, get)
        self.assertEqual(urls[0], 'https://git.example.test/api/v1/repos/sam/plugins/releases/latest')
        self.assertEqual(rows[0]['source'], core.source_id(REPO))
        self.assertEqual(rows[0]['identity_source'], identity_source)
        current={'Tool': dict(version=[1,0], sha256='a'*64,
                             identity=dict(id='sam.tool',source=identity_source))}
        row=core.plan(rows[0], current, {}, [9,19,0], 'windows')
        self.assertFalse(row['eligible'])
        self.assertNotEqual(row['status'], 'Identical content')

    def test_gitea_uuid_attachments_are_bound_to_release_metadata(self):
        uuid = '12345678-1234-1234-1234-123456789abc'
        url = 'https://git.example.test/attachments/' + uuid
        self.assertEqual(core.release_asset_url(REPO, dict(browser_download_url=url, uuid=uuid)), url)
        with self.assertRaises(ValueError):
            core.release_asset_url(REPO, dict(browser_download_url=url, uuid='another-uuid'))

    def test_invalid_manifest_source_and_publisher_are_rejected(self):
        for source, publisher in [(None, 'github:sam/plugins'),
                                  ('gitea:https://other.example.test/sam/plugins', 'github:sam/plugins'),
                                  (core.source_id(REPO), 'not-a-source')]:
            with self.assertRaises(ValueError):
                core.manifest(dict(format=core.FORMAT, schema=1, source=source,
                                   identity_source=publisher, plugins=[]), REPO)
        with self.assertRaises(ValueError):
            core.manifest(dict(format=core.FORMAT, schema=1, source='github:sam/plugins',
                               identity_source='github:other/plugins', plugins=[]), 'sam/plugins')

    def test_invalid_json_and_download_limit(self):
        opener=MagicMock()
        response=opener.open.return_value.__enter__.return_value
        response.url=REPO+'/releases/download/v1/tool.zip'
        response.read.return_value=b'12345'
        with patch.object(gitea,'build_opener',return_value=opener):
            with self.assertRaises(ValueError):gitea.fetch(response.url,4,REPO)

if __name__ == '__main__': unittest.main()
