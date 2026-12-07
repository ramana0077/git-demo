"""jl_remote.py: drive a Jarvislabs ComfyUI container over HTTPS only (no SSH).
The API key is added by the network proxy; the instance password is fetched from the API at run time
and never printed or saved. Usage as a module: J = Remote(machine_id); J.sh('nvidia-smi'); J.comfy('GET','system_stats')."""
import json, os, re, sys, time, uuid, urllib.request, urllib.parse, http.cookiejar, ssl
BACK = {'IN1': 'https://backendc.jarvislabs.net/', 'IN2': 'https://backendn.jarvislabs.net/'}
def api(path, region='IN1', method='GET', body=None):
    r = urllib.request.Request(BACK[region] + path, method=method, data=json.dumps(body).encode() if body else None,
                               headers={'Authorization': 'Bearer proxy-injected', 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=120))
class Remote:
    def __init__(self, mid, region='IN1'):
        i = api('users/fetch/%s' % mid, region)['instance']; self.i = i
        self._pw = i['password']; self.lab = i['url'].rsplit('/lab', 1)[0]; self.ep = i['endpoints'][0]
        self.cj = http.cookiejar.CookieJar(); self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
    # ---- ComfyUI (port 6006 endpoint), Bearer instance password ----
    def comfy(self, method, path, body=None, raw=False, ctype='application/json'):
        data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
        r = urllib.request.Request(self.ep + '/' + path, data=data, method=method, headers={'Authorization': 'Bearer ' + self._pw, 'Content-Type': ctype})
        for k in range(60):                          # ComfyUI takes a few minutes to start after a resume: retry gateway errors
            try: b = urllib.request.urlopen(r, timeout=300).read(); break
            except urllib.error.HTTPError as e:
                if e.code not in (404, 502, 503, 504, 520, 521, 522, 523, 524) or k == 59: raise   # 404 too: the endpoint route can lag the resume
                time.sleep(10)
        return b if raw else json.loads(b or b'{}')
    def upload_image(self, name, data):
        bd = uuid.uuid4().hex
        body = (('--%s\r\nContent-Disposition: form-data; name="image"; filename="%s"\r\nContent-Type: image/jpeg\r\n\r\n' % (bd, name)).encode() + data +
                ('\r\n--%s\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--%s--\r\n' % (bd, bd)).encode())
        return self.comfy('POST', 'upload/image', body, ctype='multipart/form-data; boundary=' + bd)
    # ---- JupyterLab: password login, then run shell commands through a kernel ----
    def _jlogin(self):
        if any(c.name.startswith('_xsrf') for c in self.cj): return
        self.op.open(self.lab + '/login', timeout=60).read()
        x = next((c.value for c in self.cj if c.name == '_xsrf'), '')
        self.op.open(urllib.request.Request(self.lab + '/login', data=urllib.parse.urlencode({'password': self._pw, '_xsrf': x}).encode()), timeout=60).read()
    def _j(self, method, path, body=None):
        self._jlogin(); x = next((c.value for c in self.cj if c.name == '_xsrf'), '')
        r = urllib.request.Request(self.lab + '/api/' + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                   headers={'Content-Type': 'application/json', 'X-XSRFToken': x})
        b = self.op.open(r, timeout=120).read(); return json.loads(b) if b else {}
    def sh(self, cmd, timeout=3600):
        """Run a shell command on the instance via a Jupyter kernel; returns (exit_code, output)."""
        import websocket   # websocket-client
        self._jlogin(); k = self._j('POST', 'kernels', {'name': 'python3'})
        x = next((c.value for c in self.cj if c.name == '_xsrf'), '')
        ck = '; '.join('%s=%s' % (c.name, c.value) for c in self.cj)
        ws = websocket.create_connection(self.lab.replace('https', 'wss') + '/api/kernels/%s/channels' % k['id'], header=['Cookie: ' + ck, 'X-XSRFToken: ' + x],
                                         timeout=timeout, http_proxy_host='127.0.0.1', http_proxy_port=int(os.environ.get('HTTPS_PROXY', 'http://127.0.0.1:0').rsplit(':', 1)[1]),
                                         proxy_type='http', sslopt={'ca_certs': '/root/.ccr/ca-bundle.crt'})
        code = 'import subprocess,sys\np=subprocess.run(%r,shell=True,capture_output=True,text=True,executable="/bin/bash")\nprint(p.stdout[-20000:]+p.stderr[-5000:]);print("__EXIT__%%d"%%p.returncode)' % cmd
        mid = uuid.uuid4().hex
        ws.send(json.dumps({'header': {'msg_id': mid, 'username': 'c', 'session': uuid.uuid4().hex, 'msg_type': 'execute_request', 'version': '5.3'},
                            'parent_header': {}, 'metadata': {}, 'content': {'code': code, 'silent': False, 'store_history': False, 'user_expressions': {}, 'allow_stdin': False}, 'channel': 'shell'}))
        out = ''
        while True:
            m = json.loads(ws.recv())
            if m.get('parent_header', {}).get('msg_id') != mid: continue
            if m['msg_type'] == 'stream': out += m['content']['text']
            elif m['msg_type'] == 'error': out += '\n'.join(m['content']['traceback'])
            elif m['msg_type'] == 'status' and m['content']['execution_state'] == 'idle': break
        ws.close(); self._j('DELETE', 'kernels/' + k['id'])
        e = re.search(r'__EXIT__(-?\d+)', out); return (int(e.group(1)) if e else -1), re.sub(r'__EXIT__-?\d+\s*$', '', out)
if __name__ == '__main__':
    J = Remote(sys.argv[1]); print(J.sh(' '.join(sys.argv[2:]))[1])
