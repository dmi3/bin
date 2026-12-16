#!/usr/bin/python3

#  Decription
#  -----------
#  Wrapper around [webpreview](https://pypi.org/project/webpreview/). Takes url, downloads a preview image
#  (or image iself, if url points to image) and returns formatted markdown with page title and description.
#  Useful with clipboard manager. [Read more](https://developer.run/70)

#  Requirements
#  ------------
#      pip install webpreview

#  Author: [Dmitry](http://dmi3.net) [Source](https://github.com/dmi3/bin)

#  Usage
#  -----
#      $ url-preview-md.py img_directory url
#      $ url-preview-md.py ~/img http://developer.run/70
#      [Markdown Url Preview](http://developer.run/70) Markdown Url Preview in text editor.
#      ![](/home/dmi3/img/2023_09_01_developer.run_url-preview-md.png)
#
#      If you have raindrop.io api key, add it as last argument to try it if webpreview finds nothing useful
#      $ url-preview-md.py ~/img http://developer.run/70 e2b0e47c-8a03-11ef-b1b2-13950b80fc62


import os
import re
import sys
import shutil
import requests
from urllib.parse import urlparse, urljoin, quote_plus
from datetime import datetime
from webpreview import webpreview
from webpreview.models import WebPreview

d = os.path.expanduser(sys.argv[1])
os.makedirs(d, exist_ok = True)

url = sys.argv[2]
raindrop_api_key = sys.argv[3] if len(sys.argv) > 3 else None

headers = {"Accept": "*/*", "Origin": "https://google.com", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"}
exclusions = ["amazon.", "x.com", "twitter.com", "youtube.com"]
timeout = 3

if url.startswith("file://"):
    file_path = url[7:]
    file_name = os.path.basename(file_path)
    path = os.path.join(d, file_name)
    shutil.copy(file_path, path)
    print("\n![](%s)" % path)
    exit()

p = WebPreview(url, None, None, None)

if all(x not in url for x in exclusions):
    try:
        p = webpreview(url, headers=headers, timeout=timeout)

        # If link is image - use it
        if p.title == None and p.description == None and p.image == None:
            h = requests.head(url, allow_redirects=True, headers = headers, timeout=timeout)

            content_type = h.headers.get('content-type')
            if content_type != None and content_type.startswith('image/'):
                p.image = url
    except:
        print("Unable to fetch url:" + url)

# if failed or url was excluded - try external service
try:
    if raindrop_api_key != None and p.image == None:
        response = requests.get(
            f"https://api.raindrop.io/rest/v1/import/url/parse?url={url}",
            headers={"Authorization": f"Bearer {raindrop_api_key}"},
            timeout=timeout
        )
        data = response.json()

        item = data['item']

        img = None
        for m in item.get('media', []):
            if m.get('type') == 'image':
                img = m.get('link')
                break

        title = item.get('title')
        description = item.get('excerpt')[:400]

        p = WebPreview(url, title, description, img)
except:
    print("Unable to fetch url:" + url)
    exit()

image = ""
if (p.image):
    try:
        u = p.image
        if not u.startswith("http"):
            u = urljoin(url, p.image)
        r = requests.get(u, allow_redirects=True, headers = headers, timeout=timeout)

        if not r.ok or not r.headers.get("Content-Type", "").startswith("image/"):
            image = " Received not an image: " + u

        else:
            a = urlparse(url)
            i = urlparse(u)
            filename = "_".join([datetime.now().strftime("%Y_%m_%d"), a.netloc, os.path.basename(i.path)])
            filename = re.sub(r"[^A-Za-z0-9._-]+", "", filename)
            filename, ext = os.path.splitext(filename.lstrip("/"))
            if ext.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif", ".bmp", ".ico"}:
                ext = ".png"

            path = os.path.join(d, filename + ext)
            pcnt = 1

            while os.path.exists(path):
                path = os.path.join(d, "%s_%s%s" % (filename, pcnt, ext))
                pcnt += 1

            open(path, 'wb').write(r.content)
            image = "\n![](%s)" % path
    except requests.exceptions.RequestException:
        image = " Unable to fetch image: " + u
    except:
        image = " Unable to save image (check that name and path is correct): " + path

descr = ""
if (p.description):
    descr = " " + p.description

a = "<%s>" % url
if (p.title):
    a = "[%s](%s)" % (p.title, url)

print(a + descr + image)

