# Run this file directly with Python. The launcher passes the native
# Streamlit theme option before the server starts, without a config file.
if __name__ == "__main__":
    import subprocess
    import sys
    from pathlib import Path

    from streamlit.runtime.scriptrunner import get_script_run_ctx

    if get_script_run_ctx(suppress_warning=True) is None:
        command = [
            sys.executable, "-m", "streamlit", "run", str(Path(__file__).resolve()),
            "--theme.primaryColor=#235d45",
        ]
        try:
            raise SystemExit(subprocess.call(command))
        except KeyboardInterrupt:
            raise SystemExit(130) from None


import streamlit as st
import pandas as pd

from hashlib import sha256
from io import BytesIO


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(page_title="SEFE LNG Exposure Dashboard", layout="wide")

# Original supplied SEFE logo, embedded so the app is a single file.
SEFE_LOGO_PNG = (
    'iVBORw0KGgoAAAANSUhEUgAAAasAAACiCAYAAAD/aeIRAAAQAElEQVR4Aey9CZylVXXuvd6aupt5EpkEbQVEQGUSRY1jO0uM8ZpI'
    'bozJvYk3g5qb+8VEk3sviTGaxCQmOESixqjoVTRRgwEDGJwH5kFkqgYEBRQBkaGrTtVZ3/9Ze7/nvOfUqTpV3VXd1c0+v733etaz'
    'hr3fVXXWpoYuRqy8SgVKBUoFSgVKBVZ5Bcpltco/QOV4pQKlAqUCpQJm5bIqnwWrvwLlhKUCpQIP+QqUy+oh/ylQClAqUCpQKrD6'
    'K1Auq9X/MSonLBUoFVj9FSgnXOEKlMtqhQtc0pcKlAqUCpQKbHkFymW15TUsGUoFSgVKBUoFVrgC5bJahgKXFKUCpQKlAqUCK1uB'
    'clmtbH1L9lKBUoFSgVKBZahAuayWUMRPfvK/jL7tjFP2fMfHXrXP2854+fq3ferl6/8m5inIwfM9nzplfcyzkGf92vr39M0Pos+Z'
    '5/3a+g+e95sxz0AuND913u+u/9RX5p9nYevMC393/VkX/mHPPA998Dx1/XlXnLr+K0PmhdhjXve29Rf2zcsv/6udl1De4rqiFSjJ'
    'SwW27wqUy6rx8fvDM1685//+8EufceqHX/obf/Lhl/35Wz5y8sfe8tGXfe3PPvpz1731jJ+76/qZ2Rmvpu5qVa0fVaMjkyMzo5Mz'
    's2OTs+2ZyXZ7dtK9PWnWnqzMJ0cqmxwdscmZkWpyFt82vu3Z1qTPzkwavpXPTo7g38J3pvLJWfzb+PpoNWmtkclqZmZyZHaW/LPk'
    'b0+23cnPNJu0qpqsmCMjI5MzozOTszOzk218vd0mt09W+PKBnRy1anIGv1n82iOjk95iktfwr2bbkyP4t9o+OeM2OUveNv5ejUwa'
    '/tVIa3IE3xnOO0vuNr5OXk1KlvYndwvfmdHRydnWzGSbvE5ew7ci7+ya1gvxLaNUoFSgVGCLK0BP2+Ic22WCU9/30p3e9MEXPuPN'
    'H3zxH/3RB1/yb3/8Ty/63niruqtq2wXu9j639pvaXr2K5nySmx8Kt6exgBGsbsa6BBwBS44hKu+h3Si1zqAZEC6wJOdZBCbZEs9A'
    'XkUoN5NtSaH9mCjUJ+lNzKFl5QKELaNUoFSgVGBxFVjI66FzWblVv/f+5x7z+/+44c1v/Mfnf/nB0dY93nYupvafubVf4l49Ihpv'
    'NGYatLsQjbgXiwiL7I5NXovGEaAI0pAlVEnN+XJh4yMYZ9M+YIIZ/Ty68oXPwpjgJZ6heTY24QzN8wzEyQ3PMkoFSgVKBba8Ajv2'
    'ZeVcUO9+9kn/8x+e887/9b7n3jIyW11iXr2VZv10Guy4Uz8kKs3dmBChD8EEyAORY6TpklD8UBxO8lpCPPv0nDWUFB8Qu/ZXVqVf'
    'BCZY3gjFNi+jxWA26dmXGO2p2eCBZZQKlAqUCixLBXbIy+r173zuwW9417P+5A3vffZN7cq+Rld+A+31wLiIckOlSzNo1JSxy6Pj'
    'GDpBuGafuTwGeSCyTRoBDKEhvDahwcuTAIbQ0Biisg97cm4URsJxZhJJQ2QejaCwaYc+jJNYRPaTRjBDaAhPMs4QuQmQ1o/5WRoe'
    'ixzFrVSgVKBUYIEK7DiXlVv1m6c944W/ddoz/r091rqxbf5/aJ4HOw+PTI23D0MyaNQ9PDpBEaOWvQAmWB6IHCNNjVsxQ3E4yWsJ'
    '8ezTc9ZQUnxA7NpfWZV+EZhgeSMUu/QLlG1zLPEoUbfYF6WMUoFSgVKBZarAdn9Zve7vX7jmte986n977WlPv9K8/e/m/kJ65Yha'
    'Z7NxzofxZ8ibRk1g+Kl9b61mr31iP86wKIwfH/w4p84L5gEY/Ty68oXPwphgnQCR/aQpTvFDMU6coXmeGkOXUSqwI1WgPMs2rMB2'
    'e1n9xvuOG//vf/2UV0/N3ns19Xu/tf1I+qta64CmSxPGqW6iaq9NTACj3wcdx/BT1gUwwfJA5BhpHIYhNIRXYi5KeRLAEBoaQ1T2'
    'YU+eDYWRcJyZRNIQmUcjKGzaoQ/jJBaR/aQRzBAawpOMM0RuAqQJl98GpChllAqUCixLBba/y8qt+m9/9ZRTZu+buMYq+2ea4nr6'
    'I8VQk9Wcr/FjkxfOxNCA8WtgujGj3wfdsx8RuGefuTwGeSCyTRoBDKEhvDZhH3kSwBAaGkNU9mFPng2FkXA8I4mkITKPRlDYtEMf'
    'xkksIvtJI5ghNIQnGWeI3AQkrVxXlKSMUoFSgWWowHZ1Wf3yXzzp+Ne848SvtKv2GTTFuKRoq50mGu1ejZJO2eS7WAiv8JmLScTo'
    '59HdjP1yw87x0rSPcmVMsBAix0iTXX5DcTjJawnx7MMnQZxN+4AJZvTz6EofPgtjgpd4BuqhCOVmpiNoDzaUUmapQKlAqcAyVGC7'
    'uKxOedvRe/7yXxz//qryb9OYn8pUe6SvpqbImrEqgkbTZDR8ehuq2mjkwKkfk4hBDlJ1fdBxDF1ZF8AEywORY6RpH8UMxeEkryXE'
    's0/PWUNJ8QGxa39lVfpFYILljVBss3aLwWyS950tX1hRiTJKBUoFlqMCq/6yetXbj31pZRNX0GP/G5dFRfukidI0IeZimOiVkpr4'
    'qe3KFx6GWFbpVI98Se/DkAz8enh05YjYhTHB2hWR/aQpTvFDcTjJawnx7NNz1lBSfEDs2l9ZlX4RmGB5IxQ7Xx3n49mEfcvY2hUo'
    '+5UK7LgVGFmtj/ayU5+4x6veeszHrW2fo10exKRx0hznbbTY1F5lj15JRMYgYlnhWTMWIiZ85mKcGP08unIoJvbK8QMwwWIROUaa'
    '4hQ/FIeTvJYQzz58MJsXMMGMfh5d6XUW7bAAJlgeiBwjTXGKGYpx4jxllAqUCpQKLEcFVuVl9V/+9JinrBnzi9vmv5ia7/yXQtjn'
    'aZxEDWm0NGGqGDnUhPswwYx+H3T6cMTEvuwSsXN5guWByDZp8lX8UBxO8lpCPPusomfgKGWUCpQKlAr0VGBzldV1WblVr3jL0X9g'
    '1exX6Onr6dK9zRoyLgmf74KgWctHUZL44Uka8YEGYGxUL+Wdiwlg9PPo5I6Y2Ivc2m8AJlgsIsdIk6/ih+JwktcS4tmn73kIZvTz'
    '6Eqvs2iHBTDB8kDkGGmKU8wCeHZ2hpOUUSpQKlAqsOUVWDWX1cl/cfiuL//To870tr2dS2CUtkhz5AHVFOdriB3bfJcFWWioWMmV'
    'MOsALBYv5dOMbeEyJoCB3sOjk5uz6nTYc7y0Pl5GvBGssoXPYnEEKGIJ8eTuOWsoKT4g9ng2yfnP3Xw2gpd4BjYqo1SgVKBUYJkq'
    'sCouq5efevT66oEx/abfz9M+1ReZgZA8aaexwkXvltRcTKNNfniSK2HWAVgsXtpLM7aFy5gABnoPj67zhM/CmOAlN3syEsZKfoIZ'
    'CSd1GMbec9ZQUr6A2EnECpefWzss8DxyTP6s8gv/+THb9I6ilQqUCpQKbGYFtvll9bP/+3EnzrRb36BdPpbeST+k+UUThIEIjcaI'
    'QSwCBp21ixt+za8GuhhvYsjYjVE2xcFjzbwQXsHPxTgx+nl05VBM5MzxAzDBYhE5RpriFD8Uh5O8lhDPPnxiRB20D5hgRj+PrvTh'
    'szAmeNFnKL+5roKXWSpQKrAcFdiml9WL//jwk2et/Z/u1b7RUNUGF2iaCzZKp8kuGI+d3FwlpEmYdQAWi5fyaVLlOFvGBDD6fdDJ'
    'HX4LniGSySPlUIw05V4UDidFLCGes8W2SO0DJpiBDo4zB4+u9IvABC/qDGbluqLEZWxfFSinXaUV2GaX1YvefPgraZSfYq6jTar/'
    'MQMh82WhltjXQGUMLzVV2cIHRlhc6PPFJz+spEmYdQAWi5fyafLB45zJDwxg9PugL+oMJIic8tdknzjzYrE2WXoMUenMsXc+Q8bd'
    'Z8tnCH5hTDKdGpH9pCmOjWCCL3cVdS6jVKBUYFkqsE0uqxe86dG/0rb2x+hr48veKNUwo3HS0AdiWikbY42Giou8B2D8KHH3fETg'
    'HDo8AYx+H3RyJ5+FMcHz7Ms+ssRe82FtMp9tPp7zcO44m3KD4wwZd3n8lD74hXHEL3DW8nWVilxmqUCpwHJUYKtfVs9702Ne4VZ9'
    'gEY3Gg2Spwi5iOYYftEcI0iINLmhSlMOp1lLhj4fTjFYe+Ijv+IjVj7M2AoZOYmQ1IQnmIENnGKFmcoRPgtjgrUTIvtJU5zih+Jw'
    'ktcS4tmn56yhpPiA2LW/sir9IjDB8kYolvpIUxzxpCyjVKBUoFRgWSqwVS+r573psJeZj3zcvRqNXuZqcEweZdmbvXJH46SBDsTs'
    'mw4xsNFizbxQzhF5ejFOjH4fdHLHMy14hnhweaQcipGmfRaFw0kRS4jnbLEtUvuACWagg+PMwaMr/SIwwQPPQLoySgVKBUoFlqUC'
    'W+2yet4fHv5sb1efoP+NmVX0N6bxUjPUDKgGyVTrwzEa5xBMInkgiFOMNOUTlgw9XzBzcIrBOjg+/OXD7DkfEcqtCU8wo98HfVFn'
    'IEHkkb8muTv7LgZrk8X4NX3YJ7ZFxt6hLPszzJa/ZEthl3uUfKUCD80KbJXL6rlvPOqItlefoq1OmOdLqlxY+XLQhcEnX1wawprN'
    'i2UxmMrGUKzm4mIISWeIvfMZMo7/UAic8y0Ck8zwRrAqOSnLKBUoFSgVWI4KrPhl9czff9x+brNnu1d7mi4o41UurNzUuVScxi5N'
    'zb2D4dBZO41/OI4AZVpSDFHZXzvoY4OMc+SzBRaXde1AUFxmAzDJxCJwIl0ZpQKlAg+9CqzEE6/oZXXcbxw3PlKN8K2/6hAd3rmk'
    'rFxYNPL5G7+MXA0IVvo96xJwBHQuCw+VDADGPDx2y+fBiRApac8eHj+M811STZ7g2Kv8NiAFLKNUoFRgWSqwopfVrrtt+hua2M8Y'
    'l5RzSenEDjawGy9wSOk1djVFpswdjI4juQykXsgMhFRv7WIRoUUsthQhmhkWJLzsskVe9MDY0UOTHQyDP2sPRu85HxHhn3gCGAnH'
    'mWWL/NlvCCZYHghy9OxLvCzKNy8fBnktIZ59+p6HYEY/j6702l87LIAJJmO5rihCGaUCpQLLUIEVu6ye9f8dfYpZ9TvWuYT0s6rK'
    '9HI40wVlvMD0PAD2GruaIhN2WZq98hn52CjyzcHZFnzCcS0oTjENHit9mFW2nvMRIU4THicGfuDYM3h05VsEJli7InKMNMUpfigO'
    'J3ktIZ59es4aSooPiF37K6vSz4cbfPlHwRSujFKBUoFlqcCKXFY/83tHPaLt1bus/0KKy6hcWPTzfAnoAsiX3IBLACexiOwnjWCG'
    '0BBeNwq55UkAQ2hoDFHZhz2NF4Fx2QaEk65MOCZeHPsM4Akpo1SgVKBUYFkqsPyX1ak2YiMjH+F0ezqXk21HF1ZVjdj46Fpbt3YX'
    '23WnvWz3nfax3Xfe23bbSXMf220O3st2wy/xe0XMrvgodtd10ve23SQ1yRFc4D1tF+Qu65A7MWssfe1etstaccyMd4bfGS7muj1s'
    '57Wae9rOTQy305o9FkVkygAAEABJREFUbKc1e9pOHbyHjY1M6GrJFxCXijTPF8xAjM3wC5+ECWYkHBeUbBGb/ebB5ZuAFLKM1ViB'
    'cqbtsALLflk9/d4n/oG1R57htsBXUFxiC9qJ9fChok6T1AxYY8mFGyUeNNgIUisFw7jZ2Oi4PWz3A2z9fkfa0Y96ip105Attw7G/'
    'aCc/+dfsJU9+jb3ghF+y5zzxlfaMx/+sPe3ok+3pRzGPfqk97SjmkS+1px71EnvqkS+xkx7HRD4F+ZQjXmxPruVjX2RPRj/xiBfZ'
    'iY99oT2ploe/wE5APwF5/GHgLI8/9Pl23GFM5LGHPs+OPex5dgzymMdssCceusEkj3n0c+2Jj2Ein7B+gz0B+fj1z7HHP+q5djTy'
    '6Ec924561HPAks+yox75bDvyUc+yIx/5TNtjl/2NAjD0/JpSJTXnw9iidMhcewrIQO/h0alpXGDaoQ9b+T4g1SqjVKBUYDkqMLIc'
    'SeocT/u9JxxmVv0fehZdsKJ9bfsLa6Qas313P9COetSTuIBOthc/6dVcPC+2x68/yR69/1FcXAfylcguHJtScHDar+lFj0ZkDZ4H'
    '4nmCQgZB80avNQISiyc4WVjBNa+AGqvBYyWateEzH9+N5Uw5CYjNYiiJXJDScUgDDi/yayNQ1pOP9komLAAGbjVGki35JEwwI+Eu'
    'j669CAZhJ3fG5a6igGWUCpQKLEsF6NDLksdM3/7z0fe7V2vNdFEZXUty619YVlW27x4H2QmHP9tOPuk19jNHv8QOP+iJtvdu+9kI'
    '3+qjt3I4o7Em5CHUaqHBGWFHj/aNhCcCLeHBPjWLZ0qa/bu8kkYqpZnHRxcB5gViyZeTgNgsBiFofbwsyqephHhwBFb8WIdgeZCB'
    'cyqeECkpRrt1ePwwJp8uLt8GpEhllAqUCixLBZbtsnrq3cf/qnv1dJ0KidBFhYhv522dC2u3nffk22ZP51t6r+arqJfaIfseZqMj'
    'o+rRNFnOAqKngmmoUpk18mTAI0hkEDRm9FoLKkeAM+rzqVltgxPhsbJBSHQF1FgNPqhYlhKLb04CYrMYZEFr8Gwbp9c+migM+Wgq'
    'RlJzPoxNWUmk+EjdwMFJV1aMoWdMWBmlAqUCpQLLUoFluaye+san7spp/oxJH57vYpqPJ2rYhWZcfOEjX5pnNEeaqyRzj132tic/'
    '9rn2/ON/wQ498GhbM75O7RJn+UgQkwRrjWuJD94YOHusSVPjTWgO34mY1yfnJp2aNyJl4qyESCXFcJ/hseTICUHkjEF+tJpHsi37'
    'i0sThZFwr03xg3g4ZcVZZyIljnDSe3hxMiHZAVMZm1WBElQqUCrQX4Fluaza09P8nKraz7lUtIFzsXQlF00okst7Ye2z+/72rCec'
    'bC844Rfskfsdzu7Kr0bJhk7TzA3TwR2tBzd8k9Ociyl7zOGb+Qb71CyedW6OpURxhD6sSyCoWJYSi29OCGKzGGRBg2dlS9YeHArV'
    'Ea+pGEnN+TA2ZeVZdFYy4AgnvYcXJ5PzI6vyjUBKU0apQKnAMlRgiy+rk377pEPMq9el5tV/Ialp6QIRz2m5xJwrBUQD7edhh9mJ'
    'dXzGx9faiYc/yzYc+/O2314Hs4mGkwAZgoYpDZwR+yUCCqcmrj2gPaxzfGuPZM5auHZxRn2xNdvIHVt3eQVEKnhdAggLnc1CQszH'
    'd2PJl51BbBZDkXIhH6zy4QOCY0XHwEg4qcMwdmXFWWciHRvBSe/hxUGUu4oilFEqsGNWYGs/1RZfVu3R9v92r9aYLhLjxWXiYBBN'
    'UReS+pnkll9YVlW2fv8j7Gef/Gp7zIFHmbKSnYbLbt5B7IsOCyWyRnN4GZMPzVUhzBp5MhAbJDKIBXJ0svX51Bmxp6TkUs4ur4CU'
    'fX4fXQ5ELRBLvpwERKIYhKDBs7INaw8OhZziNRUjqTkfxqasPIvORAYc4aT38GGBKaNUoFSgVGDLK7BFl9VJrzvp0bSkV+sYziVl'
    'XB/oNC9dTPkqCR4qpHhDkWzapdd8LXvtO6/bzZ5/3CvspCM32JqJdTiRRmvakIaLAqZtArCBWYfyXZ8cSVxGNHelytoCfDdHB/XF'
    '5hykU4NH5HN1eQWwhUzAhGL1rs/wWHwjKJ8DDBP5SMOeaABGA4dTQ0+x2qvXr8mTh5Mmn4TZhJFwzZcvrChSGaUCpQLLUoEtuqxa'
    'VfuP6HLjziWl0/iCFxLNbkH7/BfWQfustxc/6RfsYbvvR5IYbJcvMxBnYE2NUjgjmic0hCdRozm8MiafHImihhth4K69gxbIMZ9P'
    'zk3STm6wEsUWfXg+n/n4bh72yQlBouO5FefwiWPtwaEswi89m5Mo8nHmkNLB2ix0sKTxUytgGaUCpQKlAltcgc2+rE58w4kPr9oj'
    'r3JdVK4mli+PBS8k/Ba0VzRMngkfUpJ51I459CR71hNeZBP8nMpgTC+MDFDeE5QDa4FMHvRRrDRnVkjGYJ6TYcOJgOQBA4ZRD0Ys'
    'JQexKVtfbM6hbHVusJzqPZs4NXzlwgn/2mc+vhvLPtlZvoRyGnGayiep2cQExBCv2bTNh/GLoyHZhHAcG7h8aUV1yigVKBVYjgps'
    '9mXVnh17A81prcXFwqWB4vkycTgDu/ECOxhEL8UPsLA9XVgTo2vtecedbEcfcqwZP6syXs40SzkMhWGW9cB5yQKXQOxrvGiirJCM'
    'wTydFhtOnn0FE7MZOTrZ+mIbudmHLdIO4HQqmAbWZQMzx2c+XpulPOwDYEDVWFIznU052Irc4tJEYSTca5s/prsHcXFYJMHlrlIx'
    'ytxGFSjb7mAV2KzL6in/8ynr3KvXGheFGpXVFxKKwxkv7Kzp4unYYRJP4yPG8HXjBXYwiMZa2bo1O9vzjj/ZHr7ngeZBakmXVOjZ'
    'V8amHjgvWeASiLzKQRNNYl6ek2HDyYf7Zo85ubs5OqjPp47Ezj7s1rtnEMN9dNmEayxdf22Wn5oNNLCxD4N9hmEiYwzza+bFlzPo'
    'PDHBOoNEmaUCpQKlAstRgc26rFpTo/+FzfdyLhnj4qC30bl0MXGhoDic8Rpo7/CEDIjfdd1u9oLjX2Z77/YwPDWUF+nMOq9gxnRf'
    'DRj2Zg23vGSBPVDun6mxQjIG85wMm5I1fH2wb/aYk7ubo4P6fOpI7HVutpRT2gkFvsa6BGB6zwUxH1/nkZ00xLEfgLEIzK4xlhZD'
    'CNvmGM5m5WdWUYWylAqUCmx5BTbrsnKrfp0Zu/uAC4duyMiXxyA7kSlOjVp+Ff5mu63bw1504sttt532oOmJxzFGsodTvqQ88yFQ'
    'GMAUEzgvWRAaiLy41RoUrVXEHJ6T4YXJa48OM8e39sBVATkOCGILBdaoL7aOxCUF40ccOOKACqixLp6gYllsLH7KRxIQ6VgXhcOJ'
    '88hfkzNKWzAXfpxN59QEllEqUCpQKrAsFVjyZXXsb/3MEW7V0+hbjHw5DLqQXM1tATvH94jDD7l2Yid77rEvtHVITDFqeyhcUqTE'
    'WVrOKwgfAiMD2LAFkRooh2UEQcPGrdagssccXpthRmQPlIzm+M7HE8xO7DdvbB2Jp+OUXKWkOHRtliyiE4oV/5D41JdD6A2eCPKw'
    'hziMINKxLgqH0xLjyZ3PM7s6fmg1MjEx8bjRiYlXjI1NvGl0fM0/IP9lbHzNl8fGJy4aHZ+Y3BqTva5hfnNsYuLz4+MTH0a+ZXx8'
    '/DXMEyjXOHOLB8/488xTdrS5du3aRy1UHGr4pB3pmXnWvZn9o9qRnrH5LGY77d//sIP0JV9W9LxTjAvCmXQxRr4cuHASb/RHfSUE'
    '70D5iRpkz/z42IQ979gX22478xUVnOUY4+URB4ihvADyWvYJmDGH0TDLetjykgX2QDRs45UaKyRjMK8nCIs3fMEEb0aOTra+2Jyb'
    'pPNeOuwZ51jAZ1AsYWyq/EwURjyrfBeH2TXGUuLx5ZzbcOxBA3sNl9Jnx8Yn7my7fadyO5NPiz/nM+i1yJ+jKPqjy8fxWbp+a0xq'
    'cTjzRIr/Isr5y+b2x27VPzG/zRnvHRsfP398fM3rzXbZF7/NGjzjPzLP2NFma3b2ZxYqSNtGfmNHeubx8fFDBzzv2I70jM1nGRub'
    'fcKA551DLfmysmrkFWpyxjvembz5GLzdjbd/XCy0A7CBF2PXX0XfcMwL+RnVPiTIeRSv3CGhyZUhos4PzD4umLGhMGAauYLIDRSc'
    'Ud+FwT4KJjI9X/bCv2PBEKp85vHNUXNyd3N0UJ9PHYmdfdgi7QCu91RAjXXZDPKZy5NXQZFHWJM9yC5faCFSL8STIIZ8NBcTT4AO'
    'uFXnzg8fGx//27Hxie87FwGfEiez/Z7M1T70v9V5NpX9u7Hx6ZtHx9e8lwPXP7QFllEqUCqwpMvqib/1zCd6u3qs0QXU5EKC6XaM'
    'fDnExVJfKJLwruaGNGSf/YTDn2IP32s/4jFqhB0/YeUOiZ75pCoviLyWfQJmrGRNPXBessAlEE3aeNEmWCEZg3lOgA0nHjw8WHLU'
    'ZuToZOuLrTNiZx92690ziOE+uoTCNS+KiHQsCbPm88sXmn3EabK3NEiGEGcUHwENfT6/Lj+7FX/Bgm8rvHxsvPUds+p3je8rMLfX'
    'sZbP7v/BhXvN2Nia52+vD1HOvWNUYDU9xZIuq3Z75Gd1eI+Lg7cU/cu4IJxJF2NUplfHHgp+89gfse8hdsTBR+KV40AxIr+anrRk'
    'E0p5hTSVF+lM5UcEzJjDaMCm+LDlJQvsgWjGuNUaFK1ZxBxeJ8KMyB4oavZydjAGsqCBs8cCOTrefT51JPaUNOfs8gpgCzaa36d5'
    'LmFFRzqWhFlJwko61kXhcOI88tdkf2nKGSZxmonfWnfV+Pi4vg10JgUZ9L1+6O1y7GWVn8Ul/LLt8vTl0KUCy1yBJV1WlY+80PNl'
    '4HGhcGG4ToQUD3ZJqI4dbPgG72pi6fLYee2u9jNHP1NWkcjE4wJmEMNqSU+20DMvbOwV9liST0B40wuFAWrYgqChwip5RjTsRGQz'
    'pkBzeB02LF5Hdpg5vrUHriTPWgomf1DIIPpis69cUjB+oSQJVECKZP95fJqXVBOnWPYgjkHOpWB2jTE8Rsdc6Tk2tvZZbtW72WdJ'
    'n8v4bw9DP6f46LBfMNgeHqScsVRgSyuw6Df4cb/xzH1oT8cblwXNIfZ1sHExuBuvxV9YVTVqz3nic2zN+Joch8g5QBYwQOOSsYSD'
    'jn2FNLUvMoKST8DaH4WBQ8MWBE8Dq80yUg+HyRo+Gc3huR4UhsgeC/hmjwVykCZl6/OpI7GnAicvMNtxTkYD6zKCmeMjXplwJX8g'
    'JJ4QoUmScA5ekI8A9iJqAb+t8MuA41a19fOdMZ5oRx07z8y0/3JHfbjyXKUCi63Aoi+rqWr0OWbVKG2K7qkLIjf/uDjQw4DUJQF2'
    'ScO1toMNLP6IRxxh++zR/KUnxeHgzDpOUJOYEFqyTdAzL2zwERpLPpfplbDBMyCSHjgvWeASKDXyWoOiHROn55DIGjwMXoTDFzYA'
    'ABAASURBVHDe5XQxwGxGjk62vticm6Sd3GA5xRH68CAf+YlXJo5KaCAkwRChSeK4NBwB1ICoeeJthb8PmL9Fpt+y42F24FHZz9m6'
    'dY/YgZ+wPFqpwNAKLPqyqnzk6fQkElZGm6K7SubmHxcHehiQBg92SSK8toPXTexkxx12HPEa+MGloTiQM+s4Qc2Il7+UbkzKK05z'
    'vvjsT14GjkkPnJcseK5AqZHXGhTtmDj2B7NiQe3BtUfHuhk55ott5PbYNO/f5bVZspBjjg9+GLfFhUWVVnRUbXvVim6wepKPjs+0'
    '9ZuNq+dEq+Mk5RQPoQos+rJyq55qXCKpF9YXg2Ru/nGhoLvxQuKrruqSMJ7tTz7iRJsY07f/RNJcsx2NoTiEMzMfUGrEy19K2lMo'
    '5RXSnC8++5OMgWPSA+clC44cSP0fPxo9KyRjMK8ThcUbvuAISwZi0cDZY07ubo4O6vOpI7HXuUkpJ9IKyZD2QdPFhEg6/opG4B4I'
    'KfcuFhEaTgzi0ACMRWBOEGNuzAr/o+CKT5Fn6DkfCrNtzn/hPRSetDxjqcDgCizqsjr8107ela51tNMdjKkmFtJ4cYkkXg2wguDC'
    'cIT8mMQxxJvtt+f+9uj9H42e7FqluPxC0UK8hGtJcQGlslcILY0Yz3zQ8OEfSzM+4bSfPJMebnnJApdA6uE40oRZIRmDeZ4cG06e'
    'fQMO9q09cJVXjgOCIoJlsE/NslsKJoI4MCEARgN3LiyMworGzDMFQqY8oeEjImFWdFYo1kXhcOI88tckNxonWsGxi/4d0l4ruMGq'
    'Sl1ZddiqOlA5TKnAVq7Aoi6r0ZGpJzo/r1L/QXJELhRHdC4GdLAYj4sDvWOv1LkIrfj23zG4oLOGOcdgZCQeE4N4VkjWxCd/1Mhv'
    'lvRkg6WxdrGRN+yxVPGV3J677mMH7H2wPXK/w+zwg462Iw4+xo565An2+PUn2tHMxz/qRHv8o55kR2s+8kl21KNOCHyUMH5HMo86'
    '5AQ78pHHM0+wxwkfcjySeTDzkOPsCOkHI/N87MHH2hHgxz7iOHvsI461w5mPPUjyGFszvo4zGy+aO2t61i7OqM+nZimpx8PlsC6v'
    'gGRJPrLIdVtcWLaCP7MaH586WGXbwjnFZ83HKvPf5tPq58zbTwUfv4XzSeYjG8yrF5Dn1/hU/HPOeCFzC0f7MVuYoISXCmzXFRhZ'
    'zOl5Qz+eN5857zwWBgxYTdAkjRfv9rALgk28Gy/esuB9d3+Y7b/X/uiMsNNMgYbN9MLXaywd7JKxaL/aH3JQvOjMA22nNbvYAfsc'
    'bEc84vFcGE+wRzxsve2z+/62+0572louivHRcRsZ6T5+bKPAekKo0deqJFQ+RCDqIDbPoPoi4HRJZI8QUJGj9kw1zFo2ZkH+QNbr'
    'k33JVucOL5xCwiugxtCRJySLohG4BEJyHIjQFNTBMOis+LAuCodT3s9X8Koya1fVlv7CwVVjoyNHtFrTv9Rqtd4zOz39mZmZma+D'
    'L97CeeHMzKbzZmamvkCef5qZnv6jmdb0k7xdvZQPzRRzM0e1x2YGLiqMd+lvjVR29Gqcs63WZxf1EJvndDWf3e9eTbM1Onr75j3K'
    '/FG0xl9YjR9bnYn3ylfnP3nX0u3WXW4O8mqUbwFC88TOJUI3YlQQfIo7Ai5EbYdysIkPQ2XHHPpE0yvUAIo38khJWIoTIyZN8gu4'
    'luQTUGrk740fqUZs71335auYo+ywgx5nD9t9P5uIX49XQJopPuXSfolNa7IlHCsEn8QB6wUqbxqoN0VQ/RFyD0OdIsVA1Z4O7nj1'
    '4cE+NUtUCs45uzw3THC60GKiyXUxOMWSiwCGIqGks580SIbQAJ4HiMGykr+77r5rp6BLB86b5Bc3bdp049JDlxLR9Z2dnTqLT+2/'
    '7zJLRvpB78iSoxYZ0G6P3Dw9PX3Vapw8wj3MFRlu1Te4DH9nNU3btOmm5X7YEffJ1fix1Zl41vuYQ8eiPvm97Uca7zQ3XlwSDqZT'
    'MdT0uVAcHi5EbYdysMHvtetedvDDHmEGNl7hh7SwqwFKUS4kRs9+aAzys5prST4BpeZ4qyoupofbEYccbQc97JD4FpvMaaaYhNOa'
    '4jOflGRg7VPjcLRpLN0RPt0lHa02Zz5Eg9MlUauSYWepcztYm2WBS7ZAZMTFAM1uULjWrGAwWLCTKGkJsxKHb/CSyR8EPz+WMfmw'
    'kpAVinVROJy09YpNPnHHNzc5p9vIm+Q7mxu/uXHs+7XNjc1xa7MsolTgIVcB3vOLeub19Doc64tDkmbPu88NyRxoJ8K5UB53yGNB'
    '9ZA/TbJWsQu6FvKEQPEaB6H9AM7MfEDUndfsaocfdIQdyLf8xkcnYNLw2iHUtGfAvCRz5pOSLY2z1Qx22nSthYTKjoHSRREWlqD6'
    'I+QeBhw0sh0qIy6DXr4TMa9PHYlnfmBcpXTOIw9xuixjYpHrYrAOFPEEMBQJBUNC1iEYJz3Oys3uB3uJe/BR34Jvxy1xs4Z71W7/'
    'uKFuDhzdnKASUyqwUAW2F9vQy+oxr3vhGreR/YxLQg0rpPHiknE4OhiDtz94kF0/F1q/3yMJ4MJxRAz501MDs5CLlTxak02Kk1NM'
    'msQLuJbKqqqy/fY6wA498PCe/weWWWX1K52n1rp8zUSq2j8ptUnbd3AA7GrQgfMClR8iUG9MUH0RcDWTzpa1BXhtgFmC/IG4JHSA'
    'OjZLKF1ACPxY2SC8JTWDwjewJCkXgbUZ3ghWErIuGq/wH7Jt80ibO/YncIy5VQc/E7uKT/VXbu7ksA8yyygVeEhWYOhlNbapOoTu'
    'N+LR1LkwXHVCSvCuc/FO45Nk0v+wdO2PfPghtnZC326H7tgT1kqoBAnSZZL0hNmXkXF4pbz6CkqX1H76hY2mOXy0dMl0HnGaXV6a'
    'Zv9+4uqZbLWGhFCzBnUGFGeXGojzCucZVF8EXOdSASs4C2IDcRkoPscF1cUZ9fnULNnyA6ewzMNpT3EhpWs3iNCHYG2mTOGrmPCH'
    'GYJtBX9mxU21JY17z/Hx8V9WlbfyvGd2evrMzZ2cdYZZRqnAQ7ICQy8r85EDnEuG/sRQs+fCcNUKKTHkwjrsQP27KsXJWZO4iE9Y'
    'a0clV1fPMRhd+8vAXDuxzg476HDbec0uaMnHQXNHsomnN0vk2eUzwXMJZb4vWZ/KbaDRy4bWXXI+5WRmPgRqPWj1AdPZsoZTRrof'
    'sGcNvrMrOLN9PjWLZ0oa54gLhkxyrnFIfBwPBCbFMpUbAgSX8tRYRMKs8ovYhbG2XbFZVQ9sSW636h/HxsffyaV1LHm2+ldZ7FlG'
    'qUCpwBIqMPSy8lnbx7gseHPTvTTU1OsLB2m8uGQG2deMr7WD9j1AQbQ2xeEbgzgPwJL4jkouSPy1JpsU5ww7rdnJDjvwMJsYm5Ax'
    '8hq88XLm3JHjMdCDWevR5WsmxWc+KbVJ23dwAOy06YD1ApXPE6g3Jqi+CDhdGopPZ8t28Tm6n9cGmCXwCKQ7hBR1bJZiUnDYtU94'
    'w9U4pHRlwhj6EKxk2iF8FRP+MPPgFfzCymy2epDH3JLBz3+qN7hVF4+NTzzAvI7L6z/HxiY+Nz4+ccbo+Jr3zTfHJib+kvn2IfNt'
    '5PoDzfHx8f8xOjHxS6Nr1pw8Nrb2WejH5b+kvnZLHqDElgo8lCow9LJq2+je9DRqUtGaaOauXonkkujymLlkHA4nRrLvv9e+NlrR'
    'EzBDMsRL0SSfS2omvqOSS2zSk23N2Bp79AGPsbHRvv8IDqfkE1CBPTPZRKXzCml2eWmaKT7zSREds09VEXieXja07oI9QtOS+RAw'
    'XZlQOhuNH5sCM9L9AJO1cO3ijPp8apYjpqTY4cApvIvTpYPOhpiT3xCMkzwQxJGQdV5stnLXVVXN3kVhlmvoNwsPNaueyafwS3ms'
    'Uyrz35hvUoDfZ/7BkPmH5Hq7plv13srto1XbP2tV+4voF83MtjeOjU88yIV3G/JrXIzvHR8f/3UusfW2DV7VSPufuKRvXk1zbGzN'
    'BjPbBtXY8bb0qjprNX1s01nGj1lKpYdeVjSxPY13HNJMksmblFGZgbu80R15e8NhZFR24D77I+HFSTguNZYOTvFSlE92YaZ39fGx'
    'CTv0wEO5qMbJl3g8uoO8Ri7jFRDZO7ox3f3k0eWlaab4zCdFdMw+NQ6rZh3GvIRPd+G82SCR+RBYQrLo0ggzWEmzqD24DMKKjszG'
    'LOAC9fl0T6Xc8gjJwwvLOXSlE6epTBgTT/wCOOLDP/vNg0m/YmNmZs1W+zdSK/YQSuy2H+Ik3jn/w606nUtscmx84tqxsYk3wu/N'
    '3Eqj2tfNDl5Vc8R3WumHr9z3nJiYOGo1TLNd9l2x5+XzbFV9bPlc41nXMBc9hl5WI5Wt87g4eDvxtMal4Ez6E0NNvckbvRY923VZ'
    'weCnVb5Ix0V2YBr4w9VYsqOyb1VV9qj9HmUT4xMyxfSe+KCUFJD2cNDckWzivcehy8ummcyZT4romH1q7EvLDlu9hE93yc+frQ0+'
    'Nf3E1znS2bKGb0ZyxTFr8No4C/IH6vNJvlrTBUQEyWss5xqHlE2ZSBX6EBzx4cMOihmAV/YP2d5/O1v+gKLsiOMwPsX/gkvrhvHx'
    'Nb/DA+ZPRlAZy1uByl7edrtyNcyxienfWt6H27GyDb2s+CDGLeFcHMY7yGlMIcE0C4beR/WFgzRe+K5ds8723GV3lIpJo4w1YYIY'
    'GWc+5ZWSeG0j7YC9DrBd1u0s2DNd+/cwKM7MfECpPTPlFtXdT1qXl6aZ4jOfFNEx+9R4OFp22OolfLoLz1tbkJlPIkei6JLAqnsA'
    '0eBzdDpzl9fGhEngEagvNvkqb0xlJUmN5VzjkLIpE6lCH4IjPnzYRzF9mO1WdPDfMV9c0Q22ffI9qOxp4+MTH+Uo8T5EllEq8JCs'
    'wNDLyqya8PoC4BJCV48ygwve1SvV1LmowIk3e/ju+5jhQ/8ykzT5sWQs3mssGkyvDGRg47XT2p3s4XvylXHsC9E3euOz0SUrLdoi'
    'ZO+SbOK6+0nr8tI0I1U+S3+yZJNXnhA0lqwkAZUfOlBviqByBAcJlbDM5BpnDWNGc3htgFmC/IF6fNKlg1l7aGoPSU2wnOf6sBup'
    'Er8wjnjtrHyKaWBbwZ9ZpaNXH5bc0SdlPYWfab1zR3/O8nylAgtVYOhl5V6N0X8YqZmjk69Sj0pSzZx3k0sy3aGRu+evqkKNJcfL'
    'jD0EvNc4iDqvWVWN2MH7dv9Ek+1gF5Ybr7wkwaUAZSi6JAKCuWZESSCDyLXv+ssYFpbMdnwElA8TECsfoH6MgYGNTcM3fNBxDF07'
    'L4AJlgcix0gjx2x7pE3KFRszM1PnmVVfsm362jqb8874zbGxtc/dOruVXUoFVl8Fhl5WZiO0nkr9MEmewePi4O1DAzNDMjEy8AM7'
    'fPoWoPGSHQFn2IxXwIwJYigOQwz8cdhnt71Nv6ouClWCMzT9EqXV61xS6ukCyT+g1J6ZbKKVMBdrAAAQAElEQVR0Xsk0u3zS2TZA'
    '5vuS9anhTMuOiHoJn+7C88qSvTKfROYw1yidLWs4ZcTFgBOZoGJPLTVu+oiLC4dEC2ElDD/Shgx/MhEUuvZaAEd8+OSYwO2V/rNG'
    'PjZa/Sof/mX/K9WUYfWNqv0nq+9Q5USlAlunAkMvq3b8tzEXCB2B/sNITduHXFi777xr4wkUj0qzM+UxtVaWjEnKSHmD5auq+Paf'
    'lDwjVDj2FeidXudq0i4l5Q0otWcmmyjvcejysmkmc+aTIjpmnxoPR8sOW72ET3dRb8eUvTKfRJfTJYHTHN/sMYfXxilHB4WP/JUr'
    'JglD8sDybWI5h97jQzSOiV8YRzwfyfAlpnKbJtWKDv3ldD6Jn80mVzN39HHSmjVrHr2jP2R5vuWvwI6Qkff58Megr+GkC4dmTRPy'
    'fDF4XBzwjhnOmfQqRmV77rq7epcMeeIn5FrIgwioGDBBjMTvveuetqbvf+2RXSToxMkvKd3V61xdCl8pyd8F58xkE+09Dl1eNs1k'
    'znxSRMfsU2NfWnvY6iV8ukuuT/bKfBKZI7BG6WxZwymjBXLoCHgRyKC2NUYqL2RcKn1YCefyxGhPxSjTAjjiw8f1E6sVv6w4vk1P'
    'T393pjV9vHn1Rp76DnE76uQ/HvX/xdpRH688V6nAvBVYxGWl5sxFQ4MyLgNnmtMSJA054MIa5SujdRNrsdZxwBjoksRbHW96aQ8k'
    'vMPvu4d+OQMdrLU5vVZi31rpSh8Qo/Na5t0GvfL+mOjHrPXo8jWT4jOflNqUtuloAOy0eUB3QFG0GEGm/bJXNibR5XR5yLnfN3vo'
    'fsCctRSczgIWq3jFdrEQZ4AMm6IbWAnn8sQon/zIjsANbgDGIFbiJ6TeWuNBfob1VzOt1kHerl7Eyd7Fxlcy43sDyB1k+PE7yIOU'
    'xygVWFIFFnFZ0dSi0XPR0KwM7Ey6ESM1bY+Lo2sfGxu37qvmawZd0LXkeEHlROqSW7e2+W8Bkw+mzohQabGvQO/0nKuHdWkpV0Cp'
    'PTPZRHmPQ5eXTTOZM58U0TH7VBWPOvWyobHQUFMMWI5ZwGULBwmuy+gC6GoYs+ccvpMve8flk/0TTpHzYSUMm+J1Dk09iXIsAkf8'
    'yPSW/i8x2H3JY2Z2durs2VbrdTOt6cczd+Yz7lg+VX6hsur1fGr8KU/+7srsk9ToArJfzLyWx9qoCX8z+t2Nuaj/MRz+W2VwxqNX'
    'YiNqchp1eu1qmrMjI5etxLM+JHNW9tbV9LHVWVqtNRuX8rEYGebMm4P3tAZvY97p9ClC2ApM72KIx043MDjZx0f7/9IE/pHI8gtd'
    'KLgcL534vXfbk2QxgklL8kk4rREqGPsK9E4nVy+D5szMB5TaM7v76Dm6pi5fcyk+80mpTdSkAxPATjNIOK9Q8ZA1n/bLWjYm0eV0'
    'eSi83zd76H7AnLUUDIcOZh2AxXIMEio3btkn8SiMhMMuP54OkXlsBIVtAL/T6MSdHGhbj02tVuvS2enpT7ZaU6fNTE//Xy6y32m1'
    'pn9hptV61gzfPmQ+drY1/WhN+Eei79WYu4KrBeae2Lr+Y6OPGKnscXyGn6iv8JC/yafcOyz91uIy/P2p6gBbiVd75JxWq3X6apq2'
    'aZP+w2ElnvYhl7Ny/9fV9LHVWczu++FSPhBDLyvjmyjOu41exFBz5u3n2gLZw6vpJft4/srKZZdrTPw9QF7QhYJTHPHou++sf0gM'
    'gGcA6pF8ak2yY98uLywafX6IjLgAEhHPlZckag/VKJg5vrWHLpKOV7higWTw8RuE4dg2LhycFNLE2ij0Hh9icEz8vPiB33vlmVv6'
    'x2bZddUP/S/Xu1+JPfjgrdP8DI0347f1FR7yH7ggf3+mNfXMmdb4gXwWf2zLnsj1J5ia37rYsnSrI7qcolRgaAWGX1aGixqTLp5a'
    'gulrJNeFw9uvw9MmuTj0lRWdETs6vgFiwR/fgLGgSwZX2fjoWP5/X5HTeMEzAPXIfK0iO3b2RZ0zvGf/bHbJlCug1J6ZbKLScwpp'
    'dnlpmik+80kRHbNPVTEoS2JTXhq9PKEy0t0AkzV4BSXR5XRJ4DTHN3v08J19AIzYX/G9OEUmfi5WwrCxaUiC5YXAFAjJSSFC48D4'
    'lf8qpl694/47Wq3pX+GDcGsvvyRNn2zrlhRRnBeogF9A6/il1TDptJ9e4KAPeRP1WUwNeH+oAanx1xJMbyJYF07DDjMyor+MnjhU'
    '3ptggZj4kyNgLOiScLvutCtZa98s4RnyyDPzWZPo2PmMk94/naz9HIeCSrkcNHckm/j0nEKaXV6aZorPfFJEx+xT6egaiU15PR0F'
    'KqNo/B0v+C6uPTrMHN/ao849257t+kAy2A8vAKOB4Tgxlwz+czEko59H53wRo0wNjLqif2h2bGzN742NT9y1WXNi4t951G01Zvg0'
    'PXfLNt9Fv720ZSlKdFTAbWSSbxF/bDVMviLXLwTFucoytwKLuqw8mj3N2NUkGxJeDc8kmTQoBnaTH0vmhFxYICYXlAewtKID1k30'
    '/xHelIukGnjUI/O1iuykoxOgzhnes382u2TKFVBqz0w2Uek5hTS7vDTNFJ/5pIiO2adGcWjzyRbGrIEz4mKQOWvwCkqiy+mSCK9k'
    'SDUCZ4/IMTPbQsLARw4ehIGvOM1gsw86CZU3Zh/GidHvg07u5N/F7cpushV9ub664AectvTpdvCKHm1Icj7b7xniMsTsi3rfDklS'
    'zKUC21UFhn7Stw0XV0NTI2bWuJbGWw9skky6IAM/UwxL5oRcWCBmHRcKSzXw31ZZHeN1PsuvtEdWQuAS0h4qFxZPy/XASm3i4bMG'
    'zshaM9MmHJcJPJ7pwgE3+S4WwosbLWLIHlI6mGBGvw+68oVPwubt6+W+SuehnKv5K6eoW29UVul/C7IFG96/qn5DcQsepISWCiy6'
    'AiPDPfv/3FJFJ9NoSC4U+hSpuIDAdMfALAl2uBwnQ0z8aXIBWdbwlVVDhakHewliZAjlmfmsSXTsq/zCinOy0Np1bEv1y9oCvCqI'
    'GdHwTcEDc8RlhV3e6dLRdmjiSAQijrUHo+OW/OdiAhj9PLpyKK8+6jN2BSlWcmzJb9ZNjE5M/OziD7esnjtTpudvQUY99/1bEF9C'
    'SwW2ywoMvazavLOMy8aZ6kEhm9jpm9KZ9CkzZEz4kCY7i/jgpDcvme6FNTYyiiM669yRY8jBaJgz32A69lV9YdHcdWYOmxEXQCKg'
    'VCTKHWgOL2NYKHhIwubL0ZrlKyuccI186QIiQBokQ4g9yCA/aZDhh1tI6X2YAAYxPTy6cuBvY2NXYVqxUVW+Rd9Kq9r2V2vWrDl8'
    'xQ44OPGeYxMTn8C0F3Nzh76q8s0Nni+uGrE3jo9PfGy1zomJiSPnO3vhh1fAq+rPVuvHVueydesOGvYUQy8rJVDvMS4bZ9LLGLog'
    'mK622ZDYu74mIwt2VlxZwQnkHFAxuKDgR0bq46AH378QLwpfhlCemc+aRMfuc23JPoCPoMQHlGPPTDZR6TmFNLu8NM0Un/mkiI4Z'
    'al6yoB6BuADkQtNPYl5exY0IDpIkDDjCMiGxqfVg5OheOuTGj4FrF4PYm5Ug1oyFUt6IVwSBNcaJ0e+D7nb7qa/+1yX9GwpSL2m0'
    'q+quJQX0O1d24Gzbr+CN8vHx8TWvHx0f/2W+2nqZ/rL5cs3R0TUvJucrlX98fOJDY+MTk3wwXtx/lKXofEat0F8F8WfwoX/Vap3t'
    '9sgWfut0KVXePn0XPLXbC1brx1bnmpid3WPB82OsbwfgQoPLg4ymy4jJG47B26aJsbt0Jv3MTNJ4OROsNaBwAjmHLJqVjVT6ysry'
    'iz0z6hXaF4YcDEA9Ml+ryI59VV5YnI7BVUAd0mFp8wCYRfJ45tg6ssNwiZhNc1FNTW8Cy84krz42oMShRwQkg1xYAIwGhuNUDhmz'
    'D5OI0e/jX8dtRUfVHtmyyyqdboIS/CKn/7vKqg9Xbv9qVfvc5ZrViJ9Fzk8oP/v8Clvql0EQmz/ItaR/9b/5O5XIUoHVVYFFXFb1'
    'pYHkHWdcNs40V5urzJq4yZlexEjAm/xMMSzCwUlXDnFmlWDmLV45PnBzkSM6vgxAPTJfq8iOfZVdWO12WyVUAeKUcU4WmhE6NJi1'
    '4zMf3/XJHsTpUlGSex+4h3j4zIHSxaKLRxZJbJEj465PsA1/9PCRRy/GidHk7WvafyXn6Kiv8G8bruTpNz+3m63ot1c3/2QlslRg'
    'ZSsw9LJqa38aPW8SEJdHAKRxMYBdUtNpYB2Ja2fIFwW7yW7yYxEOTjq5RNUz80nN8UlprDkGX8ZcvsF07DxHg+5A11k6WgYumfYI'
    'KLVnJpsoerhEnl0+E1wLQpnPydoelU224FKzF5ERF4DisoZPRnN4Iwgzhaw9gHA/ffAn+Ipj4qBLDASHXTo+wYFh4LGCWQdgsXjx'
    'sBHD0UJKBxPASD6Uc8Uvq6mpqUmz6kf2UHtV1X8+1B65PG+pgCow9LIyeqrTfYxG74oA059AukRowJAOZ5pOM2tKq1/yBWM32U1+'
    'LMLBSSeXqHpmPqk5PimNNcfgy5jLN5iOnedo0B3oOktHy8Al0x4BpfbMZBOVaiKk2eWlaab4xMt3pj0LnXWQhUNu9uCMuACSEUpF'
    'wi3QHF7GsJA8SbOfPnB3+MWlokgMXcwO4ZsltsghDgxLLGsPRuc4kUN+fZgAs7bf++PWHZdgWunBCexzK73JKst/3+z09Hmr7Ezl'
    'OKUCW6UCwy8rwyUaFo2VRg/kYFweAZBq8mCX1HSjLco3S7zTkC8Iu8nPZGcRDk46caLqmfmk5vikNNYcgy9jLt9gOnaeo0F3oOss'
    'HS0Dl0x7BJTaM5NNlLqnZJpdPul6PqHK4tfJ26nxW94zcuclC+oYKO4ARYfGUkem/bIG3/VJ3N33/ShyyC8uGGn49eIUFRy20Ahg'
    'yJu9yQXPmrEQXjhEjPVitPNPf+3FLegVHyPWft+Kb7KKNqDy/8Rx7mVuj6OcuVRgiyrATTQ83tVQnTYUsr40kHAG50w6G0MNmumW'
    'XkiXLWmsxLDiyIofqzNNPglgSrzVr8wnNccnpbHmGHwZc/kG07FvwwtrqrUpnYjDMMDp/IHzkgX1CMRFgVutQdG4RMzh9VHCbG2+'
    'crvzJ3dgxzMuFiySyoFDumhqGzJ4JDY8c1ygARg/do8ckRM/SWa7snMwbZXRarUupHL6VfCtst+23cR/ONtq/cm2PUPZvVRg21Vg'
    '6GWVfrSiS4K2QCPzuFik69BIzzJ4mpZkTPFM7N7UwQ5Nb2QlJ2vo8Imrc2CoR3LIGntm1CtSLuXocVfeXke5JGYbXVibpnVZ9Z83'
    '6XH2vGTBeQNxaejY6aKAZAzmVcE7773d0p9akqYYJu5xwShyDs5+XDgMNpK/Zi8PwzlYcSJFP/bZaTub4K02Wq3p32Sza5k78niA'
    'Qr+SB9wW/38wti2jVGDbV2DoZWV8G5C+xEl1SVTqXLQ6SenQIPn0bgAAEABJREFUXAYD7fCyahLAICYULTlW3S77BZQpT898VmPf'
    'DsbmXaWB8h4YGXP5BtOxb4ML675N91IPHab/vEmPs+UlC/wD0bMUx2WRxLz8j+6+NWxxORGaJHE1lrUHy8YMHolNRU9xgdg78awZ'
    'C2HjE0B+HOmbf/Pb/3ELcmuOu2fGx57Nht9m7nCDz4jvmbc3zMzMfGmHe7jyQKUCS6jAoi4r0+UQzUuXDG8fsMMZjd5NL/gASPFQ'
    'oWaMSkfTIDYULfJFhmOTh8vDm/HiXEs9c3ytdmTOhS+jw1p/LtN5WDR4Don+6QNizOWV9ggotWcmmyh6uESemSfo/k36IwT1/l0e'
    'E75JD5yXLNg6kKW86aKAZMzl77jn+2wgHyYBjPBDi3hdLoMxYfIkgMF58AIwxBIrvemDLi8cvN3+JHDrjwce+MFMa/rpHPAP2Fz/'
    'bynEdj9+zPP8X75yPJqLasX/3dp2X63yADt8BRZxWakxqYFyOURPRKqJgz2kdNUJ6VkGr7ika42J3WULRQsxEq5Fe0j2Tu/xx+bM'
    'zsjxHb0GORe+jJpEZh5Uj459K11Y90/dbzQftk9nSfsnTHPS6LWFQ7oQZMyISwM3iGyuUfAPTN1nd957R2AtionLCeckYWqsyB4s'
    'GzN4JDZ9JFNcIFImnjVjIWu3Ztqf0qm20ZyemZn+Sy6tgzjNa6jox3mEHyz+LNvcU78eepVb9R5vVy/lOQ7gef6UU5VfqKAIZZQK'
    'DL2s2qqRq0nx9ufi4D+gYXRJoNc8jR6Y+ADY8KVZaATPkgZ2ly1prMqFcGYPLz1N7+c98WnN8UlprDoDKr4MQD0yX6vIjp3nQJ0z'
    'vH9/ebiWlCug1J6ZbKJSzYTM7r5P/8EMjqDkE7DeA4WBQ8MWBC0YVgXNiIsiEdmMKZDdfMd18QsW8ou9WRJmxYU1fKHJkTXxEKEF'
    '1sccTRx6aBnDpjj4LvbzTnv9BVvyPxXUwyzHfGC21fpnviI5hWZ/4OhIdSgf1p+vrHoDJf6ryuwMnuU85vlsdnGe1/IoG5drklP/'
    'X6I6N9K133ns/3n2/2f2/hs+AG/mM/fXOdvPjVT2BC6nnZlHz7amfnt2duosckwzlzZ85BXm1Qt3xDkzs+nS+YoxWvnfbu4zR+x8'
    'iVcXP7O5z7g9xE1PTw/9R/5DLyt9vJx3mTlvMUmmg02S2eF51wUNl+zGi7cmJCNh1hgQjl/gWHjbhtRCjETf7PXH6MzOaMZ3SEDO'
    'hS8DvR6Zr1Vkx85zoM4Z3nPebHbJlCug1J6ZbKJUE/e23XOf/kpQPm8EJZ+A9R4oDMIatiB0NUCDM+LSQOeDAKUPUCBdVmk/eTFl'
    'hADhz4ru0mMSJqnImg8sP2YH533kK78GLy/UD8hjtc2pqakbZqen/6XVmvr7menpN3KJ/deZVmsD87kzrenj83zsbGv60cs1yfl4'
    'Zp0bGfttYP+XsP9rZlqt/8VF+rZWq/V+zvYZ3qj6C/VTW1o7GvoXZ2amztkRJ7XRGwcxd1C/72zuMyt2bsZVybiecUedVDz9bAQw'
    '3xh+WbXrhomMJoWkqdKzyKmmi17zNHpg5hExarsUsIQmjk4ewTSVC+TMHl56mt7Pe+LTmuOT0ljznvgy5vINpmPnORp0B3r//rK4'
    'lrRHQKk9M9lE3X3f3TYzOyPIzOeNoOQTsN4DhRF+LNwFrEHE1cANoxEEFxA2PKTd/dM7+ertztD0MYpLSZqMEIoODj1wtgU3EKd9'
    'wk5MaMoDjviEf+zttZ/VKcosFSgVKBVYiQoMv6zY1XPzdjVSV7tSc6XZgg3OmfQ5Bjy+bnphl4gpXnFSwBKaOLpihfN0yVgafuLy'
    '9D5/Ns0Wieae0uuZc3l9hj6+VpG4sDJ4DtY5w/v3l4drSXsElNozk+2Ou2/nYkk4mfN5IyjxAes9UBi4NmxB6JqABmdEXnSKMXnb'
    'dwLH5YLu8mGRH4ICBMIHWdswMBI3J0Z+zOCRxJAk+YJhzNv+j6e9/uwt/spAT1BmqUCpQKnAoAoMvaziZ1Y0T8/N28H0LYYaKM3W'
    'lRbZ5LOvwYXZ9MIfhYECZo0B4fgFzotLxtLwE5en9/lzmGyR0Fkk+2fO5Wq1TVvmGxQuSes8R1Lr1fv3l8G1pFwBpTbmPXxVtWn6'
    'wWDqWoZCrvCPpRmfsJ4tTPjJP3BessAlkD049YBN3vbd0B1q0RdWirCFYsImPwCDo3BNARhTM23/e4gySgVKBUoFVqwCQy8ra/47'
    'q9y8XY3T1fQrDsblADY4Z9LPLF4eKwt21jTwh2egglljQLhiQ0mLS8TS8BOXp/f5d/YNe3PPIPKSc7nOnqkQmQ+cFlwymGuTwfv3'
    'TyRr8ndQPfRHa79/1/dRkw3AxdDFRq7wjyXxAeFNLxQGqGELggsDVs8u9N1bLjX9puF8l1ST5wCEEcVtw0Dtw7KyRzcm24MXThtj'
    '/+jp//Mrt0krs1SgVKBUYKUqMPSy6n5lpSNwCSzywnI1WleMJnESMWm48Aw0MGuMIBo6ZFCx9PKYYrj2CJQXzzJEc88g8pJz4cvI'
    'nETmBfPs2PMzZ7ojvH9/WVxLyhUQ9fa7brPp1hRtHqUR4z1583kjqBmfsILDlOMD50Viiq/arrv1StzSRcIlMhRzQ2WfHJM00Uw4'
    '6STvzaWLHptr2qyPzr5DT1VmqYCZlSKUCqxYBYZeVvQrhhomzZTGZTRLz03WwRgZfXbxpqYG74AYxIfUkvhkAovSDKKhwwUVSy+P'
    'KYbnvULR4lrq2dyz5iRzLnwZIvLMfNYkOvb8zOKa0/v3l9G1pFz3b7rffnjPHRQj6WFqxNS1VITBhz2WAf7wDDP8jFfgvHz3lsvS'
    'H8h15+PBhO+9ZOBk6eO5lcQisNc25aixrD1Yfszg/WOnv+4b13CUMkoFSgVKBVa0AsMvK74NSF9iqHnS/GlcRrP03LwdjJHRa7f8'
    'qu1JJT4BVvydHg4y5bDmC1tDxS079vK1i/fHe22RbO4pvZ45F76MmkRmHlSPjj0/c83X0vv3l8HNZmfbdtMdN1rbUYJLuZOWcNA9'
    'eStqCRtOySdgvQcKA4eu7acP3GNX33xJxMUFxX5xneAYOhaodCENwBjEIohSTNLQKTuBsAMwjzdSvZWDlFEqUCpQKrDiFVjEZUXD'
    'UqOMJqYGSTMFG5znJutWGf2N0Wu3/KrtSSU+AVb8XfmB5NPandi6CrlR8LU5fhYv7+c96Lw098xUiLwHvoxg0pL5pMTasednDrKx'
    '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'
    'cvtBj//2ad/4uJ1a/pceVl6lAqUCO3wFhl9W8duAW3ghRZOlxUbTpllHWZEugAx+kL25b7bj27lEevIOsOPbuWTwje3gOvHgjr2J'
    'cXTpzMG+7EU+m9fOM7nxQrIavo6vOXGSzG5eHGq7INh67NTA7SdejbzHRkaOvfBdX3vat9/1jTN5zVp5lQqUCpQKPEQqMPSySl9Y'
    '0XSjieZmC6bvUiLxiGiuNFWgg21z7BE3KH8zb7bj22n27MW2lvYdYMcXI4M8+Lqc4TrxYIwM7E2Mo0tnDvZlL/LZvPZGbYwXvpHP'
    'iSPGmN28Bok/HMgcX7Oq5W5ne1W92mYeOODid335ty867cuXWnmVCixPBUqWUoHtqgJDLyvTV1bxSDRTrwK5mirYQxMvILmF9shL'
    '3w5JPqUFO3sJOphbhaF9sLtYSel1XJb4em0HE8TAj1xBww20w+PIkO+QXGzv5DNiPJJyFjDBDOLBXd5INtR+n1n1Oav816em1+x3'
    '6Xsfys88AAADY0lEQVS/9KJL3/2lj1x8+sUPWHmVCpQKlAo8hCuwiMuK6tCQoxdH81UTpu+CrYfHD87hhBy8WfaIG5S/uW+24+uu'
    '3bgEevYdYMfX8PWQ+CsM3IkHd+xN7ENykcdjb3Lia8Q6s5nL3XhhZzV8vWufAn8V+9vNRp7bumuvvS/7hy/+7GXvveD9V3/gC/rr'
    '6Ioos1SgVKBU4KFZgcZTD7+sPDfraLKKpOmChTyaLroUME0XhL6ldnKZD9s32/EdvO8AO76D83JsbM7s2JvYh+Qi3OOZ9ewoxDqz'
    'mcv5uZNZ9U03Ox3+d7ztT9u0ZnT3q04/9+lXnn7em65437nnX33mmdNWXqUCpQKlAqUCcyow9LJqW3UdUee5Vee5V+e1zc6zwJIW'
    'vMHTq8/zSvYK+0j4Gr6Kq7AbMXz1AE8curfl5+c5PskOj497lvAG9uzb3XeE/PW+SPacf18PX+3t5LLsy9WzwL7kx9e1r2bbeGbO'
    'KmzY+s7o8rXqs5VVZ7pXH7Nq5DQuolN5rt8xG3mFVXZ8ZbN7f/cDZ+9x9fvPfsrV7z/ntd95/xfe/Z0PnPu1G047e8rKq1SgVKBU'
    'oFRgaAWGXlZ27p++2//jLRvS/LMN/oW3bpiN+bYNM+ek2Trn7Rta//4XnTkFnvr3v9qw6fPviPnA5/96wwNn1fNvN9x/luY7N9z3'
    'ub+PeS/y3s+etiHNd234yWc037Phns/U870b7vmXf9hwV54//vTpGzTv/PQ/brjzTM33I9+/4Ydnan5wwx2f/KeYt33ynzfc9ol6'
    'fnjDDz6u+ZEN3//4GTFvQd7ysY9tSPPjG753Rpo3n/GJDWl+Ennmhps/cuaGGzU/fOaGjR/+NPNfNkz+s+ZnkJ/ZcMOHPvOy6z70'
    'mVde/6HP/tJ1H/zs66/70Fl/ct0Hz3r3NR/8t09f8/7PX1y+pTf083CAQ6FKBUoFSgW6FRh+WXV9CyoVKBUoFSgVKBXYJhUol9U2'
    'KXvZtFSgVGBHqEB5hq1XgXJZbb1al51KBUoFSgVKBTazAuWy2szClbBSgVKBUoFSga1XgXJZbW6tS1ypQKlAqUCpwFarQLmstlqp'
    'y0alAqUCpQKlAptbgXJZbW7lSlypwOqvQDlhqcAOU4FyWe0wH8ryIKUCpQKlAjtuBf5/AAAA///cKqSgAAAABklEQVQDAOqeQWxV'
    'Swz/AAAAAElFTkSuQmCC'
)

st.markdown(
    """
    <style>
    .stApp { background: #f4f7f5; color: #172f2b; }
    [data-testid="stHeader"] { background: #f4f7f5; }
    .block-container { padding-top: 2rem; }
    .sefe-brand {
        display: flex; flex-wrap: wrap; align-items: center;
        gap: .75rem 1.4rem; padding: 1.05rem 1.25rem;
        background: #fff; border: 1px solid #dce7df;
        border-left: 6px solid #3e752f; border-radius: .75rem;
        margin-bottom: .35rem;
    }
    .sefe-brand img { width: 146px; height: auto; display: block; }
    .sefe-brand h1 {
        margin: 0; padding: 0; color: #173d37;
        font-size: clamp(1.35rem, 3vw, 2rem); line-height: 1.2;
    }
    [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { color: #173d37; }
    [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] p { color: #274a42; }
    [data-testid="stRadio"] label { color: #173d37; }
    [data-testid="stFileUploaderDropzone"] {
        background: #e8f1e8; border: 1px solid #d0e1d1; color: #173d37;
    }
    [data-testid="stFileUploaderDropzone"] small { color: #36594f; }
    /* Selected contract/product chips use their own Streamlit styles. */
    [data-testid="stMultiSelect"] [data-baseweb="tag"],
    [data-testid="stMultiSelect"] [data-testid="stMultiSelectTag"] {
        background-color: #235d45 !important;
        color: #fff !important;
        border-color: #235d45 !important;
    }
    [data-testid="stMultiSelect"] [data-baseweb="tag"] span,
    [data-testid="stMultiSelect"] [data-testid="stMultiSelectTag"] span {
        color: inherit !important;
    }
    [data-testid="stMultiSelect"] [data-baseweb="tag"]:hover,
    [data-testid="stMultiSelect"] [data-testid="stMultiSelectTag"]:hover {
        background-color: #174735 !important;
    }
    [data-testid="stButton"] button:hover,
    [data-testid="stFileUploaderDropzone"] button:hover {
        border-color: #3e752f;
        color: #235d45;
        background-color: #e8f1e8;
    }
    [data-testid="stDownloadButton"] button {
        background: #235d45; color: #fff; border-color: #235d45;
    }
    [data-testid="stDownloadButton"] button:hover { background: #174735; color: #fff; }
    [data-testid="stDownloadButton"] button:focus-visible { outline: 2px solid #326b50; outline-offset: 3px; }
    @media (prefers-color-scheme: dark) {
        .stApp, [data-testid="stHeader"] { background: #131d1a; color: #e7f1eb; }
        [data-testid="stHeading"] h2, [data-testid="stHeading"] h3,
        [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] p,
        [data-testid="stRadio"] label { color: #dcece3; }
        [data-testid="stFileUploaderDropzone"] {
            background: #20332b; border-color: #365749; color: #e7f1eb;
        }
        [data-testid="stFileUploaderDropzone"] small { color: #c1d9cc; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="sefe-brand"><img src="data:image/png;base64,{SEFE_LOGO_PNG}" '
    'alt="SEFE logo"><h1>LNG Exposure Dashboard</h1></div>',
    unsafe_allow_html=True,
)

if st.button("Clear Cache"):
    st.cache_data.clear()
    st.rerun()

uploaded_file = st.file_uploader("Upload Master Dashboard", type=["xlsx", "xlsm"])
if uploaded_file is None:
    st.info("Upload the Master Dashboard to generate the exposure table.")
    st.stop()


# ============================================================
# DISPLAY LABELS AND WORKBOOK COLUMNS
# ============================================================

MIN_IFRS_YEAR = 2028
MTM_COLUMN_INDEX = 3  # Excel column D, zero-based.
DNK_COLUMN_INDEX = 7  # Excel column H, zero-based.
PROSPECTIVE_COLUMN_INDEX = 14  # Excel column O, zero-based.

EXPOSURE_LABELS = {
    "CARGO": "LNG",
    "PHYSICAL": "Index",
    "FINANCIAL": "Financial",
}

# Add exact aliases from 'All cargo refs', column B, if needed.
REGAS_CONTRACTS = {
    "Dunkerque": {"DUNKERQUE", "DUNKERQUE REGAS", "REGAS DUNKERQUE"},
    "Mukran": {"MUKRAN", "MUKRAN REGAS", "REGAS MUKRAN"},
    "Hanseatic": {"HANSEATIC", "HANSEATIC REGAS", "REGAS HANSEATIC"},
}

REQUIRED_COLUMNS = [
    "FIRM", "TYPE", "CONTRACT", "CARGO#/TRADEID", "PRODUCT", "VOLUME",
    "EXPOSURE DATE", "IFRS YEAR",
]
YEAR_MISMATCH_COLUMNS = [
    "CARGO#/TRADEID", "TRADESNEW CONTRACT", "MATCHED CONTRACT", "TYPE",
    "PRODUCT", "EXPOSURE DATE", "EXPOSURE DATE YEAR", "IFRS YEAR", "VOLUME_TBTU",
]
UNMATCHED_COLUMNS = [
    "CARGO#/TRADEID", "TRADESNEW CONTRACT", "TYPE", "PRODUCT", "EXPOSURE DATE",
    "EXPOSURE DATE YEAR", "IFRS YEAR", "VOLUME_TBTU",
]
UNCLASSIFIED_COLUMNS = [
    "PRODUCT", "CARGO#/TRADEID", "MATCHED CONTRACT", "TYPE", "IFRS YEAR",
    "EXPOSURE DATE", "EXPOSURE DATE YEAR", "VOLUME_TBTU",
]


def display_exposure_types(frame):
    result = frame.copy()
    if "TYPE" in result.columns:
        result["TYPE"] = result["TYPE"].map(EXPOSURE_LABELS).fillna(result["TYPE"])
    return result


# ============================================================
# TEXT CLEANING
# ============================================================


def clean_text_series(series):
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
        .str.replace(r"\s+", " ", regex=True)
    )


def clean_text(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())


# ============================================================
# WORKBOOK READING
# ============================================================


@st.cache_data(show_spinner=False)
def read_workbook(file_bytes):
    with pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl") as workbook:
        trades = workbook.parse(sheet_name="TRADESNEW", header=6)
        if trades.shape[1] <= PROSPECTIVE_COLUMN_INDEX:
            raise ValueError("TRADESNEW does not contain column O for Prospective status.")
        # Read literal Excel column C, regardless of its header. Keep text
        # such as "NA" as a value rather than treating it as an empty cell.
        column_c = workbook.parse(
            sheet_name="TRADESNEW", header=6, usecols="C", keep_default_na=False,
        ).iloc[:, 0].reindex(trades.index)
        cargo_refs = workbook.parse(sheet_name="All cargo refs", header=None)

    mtm_status = trades.iloc[:, MTM_COLUMN_INDEX].copy()
    cargo_index = trades.iloc[:, DNK_COLUMN_INDEX].copy()
    prospective_status = trades.iloc[:, PROSPECTIVE_COLUMN_INDEX].copy()
    trades.columns = [str(column).strip() for column in trades.columns]
    trades = trades.loc[:, trades.columns.isin(REQUIRED_COLUMNS)].copy()
    trades["COLUMN C POPULATED"] = clean_text_series(column_c).ne("")
    trades["IS MTM"] = clean_text_series(mtm_status).str.contains(
        r"(?<![A-Z0-9])MTM(?![A-Z0-9])", regex=True,
    )
    trades["IS DNK INDEX"] = clean_text_series(cargo_index).eq("DNK")
    trades["IS PROSPECTIVE"] = clean_text_series(prospective_status).eq("PROSPECTIVE")

    return trades, cargo_refs


# ============================================================
# CONTRACT REFERENCE MAPPING
# ============================================================


@st.cache_data(show_spinner=False)
def build_reference_mapping(cargo_refs):
    mapping_rows = []
    for _, row in cargo_refs.iterrows():
        if len(row) < 3 or pd.isna(row.iloc[1]):
            continue
        contract = str(row.iloc[1]).strip()
        if not contract or clean_text(contract) == "CONTRACT":
            continue

        references = row.iloc[2:].dropna().astype(str).str.strip()
        references = references.loc[references.ne("")]
        for reference in references:
            mapping_rows.append({
                "REFERENCE_KEY": clean_text(reference),
                "MATCHED CONTRACT": contract,
            })

    mapping = pd.DataFrame(mapping_rows)
    if mapping.empty:
        return {}
    mapping = mapping.drop_duplicates(subset="REFERENCE_KEY", keep="first")
    return dict(zip(mapping["REFERENCE_KEY"], mapping["MATCHED CONTRACT"]))


def match_contracts(reference_series, reference_dictionary):
    reference_keys = clean_text_series(reference_series)
    matched = reference_keys.map(reference_dictionary)
    candidate = reference_keys.copy()
    for _ in range(3):
        candidate = candidate.str.replace(r"-\d+$", "", regex=True)
        matched = matched.fillna(candidate.map(reference_dictionary))
    return matched


# ============================================================
# DATA PREPARATION
# ============================================================


@st.cache_data(show_spinner=False)
def prepare_data(trades, reference_dictionary):
    data = trades.copy()
    data["FIRM"] = clean_text_series(data["FIRM"])
    data["TYPE"] = clean_text_series(data["TYPE"])
    data["PRODUCT"] = data["PRODUCT"].fillna("").astype(str).str.strip()
    data["CARGO#/TRADEID"] = data["CARGO#/TRADEID"].fillna("").astype(str).str.strip()
    data["TRADESNEW CONTRACT"] = data["CONTRACT"].fillna("").astype(str).str.strip()
    data["VOLUME"] = pd.to_numeric(data["VOLUME"], errors="coerce")
    data["EXPOSURE DATE"] = pd.to_datetime(data["EXPOSURE DATE"], errors="coerce")
    data["IFRS YEAR"] = pd.to_numeric(data["IFRS YEAR"], errors="coerce")

    data["MATCHED CONTRACT"] = match_contracts(data["CARGO#/TRADEID"], reference_dictionary)
    # Recover only explicit Tourmaline MTM rows missing a reference-map entry.
    raw_contract = clean_text_series(data["TRADESNEW CONTRACT"])
    raw_tourmaline = raw_contract.str.contains(r"(?<![A-Z0-9])TOURMALINE(?![A-Z0-9])", regex=True)
    raw_aec = clean_text_series(data["PRODUCT"]).str.contains(r"(?<![A-Z0-9])AEC(?![A-Z0-9])", regex=True)
    recover = (
        data["MATCHED CONTRACT"].isna() & raw_tourmaline & data["IS MTM"]
        & ~raw_aec & data["TYPE"].ne("CARGO")
    )
    data.loc[recover, "MATCHED CONTRACT"] = "Tourmaline"
    physical_aeco = tourmaline_physical_aeco_mask(data)

    # FIRM status is still read but not used as a filter.
    data = data.loc[
        (data["TYPE"].isin(EXPOSURE_LABELS) | physical_aeco)
        & data["COLUMN C POPULATED"]
        & data["VOLUME"].notna()
        & data["EXPOSURE DATE"].notna()
        & data["IFRS YEAR"].notna()
        & data["CARGO#/TRADEID"].ne("")
    ].copy()
    data["IFRS YEAR"] = data["IFRS YEAR"].astype(int)
    data["EXPOSURE DATE YEAR"] = data["EXPOSURE DATE"].dt.year.astype(int)
    data["YEAR MISMATCH"] = data["EXPOSURE DATE YEAR"].ne(data["IFRS YEAR"])
    data["VOLUME_TBTU"] = data["VOLUME"] / 1_000_000
    return data


# ============================================================
# PRODUCT CLASSIFICATION
# ============================================================


def classify_products(product_series, exposure_type):
    product_keys = clean_text_series(product_series)
    section = pd.Series("Unclassified", index=product_series.index, dtype="object")

    if exposure_type == "CARGO":
        section.loc[product_keys.eq("NWE")] = "NWE"
        section.loc[product_keys.eq("MED")] = "MED"
        section.loc[product_keys.eq("INDIA")] = "India"
        section.loc[product_keys.eq("JKTC")] = "JKTC"
        section_order = ["NWE", "MED", "India", "JKTC"]
    else:
        hh_mask = (
            product_keys.eq("HH")
            | product_keys.str.startswith("HH ")
            | product_keys.str.startswith("HH_")
        )
        aeco_mask = product_keys.str.contains(r"(?<![A-Z0-9])AECO(?![A-Z0-9])", regex=True)
        section.loc[hh_mask | aeco_mask] = "USGAS"
        oil_mask = product_keys.str.contains(
            r"\bBFL\b|\bJCC\b|DATED BRENT|BRENT FUTURES|\bBRENT\b|\bDUBAI\b|\bDFL\b",
            regex=True, na=False,
        )
        section.loc[oil_mask] = "Oil"
        eugas_mask = product_keys.str.contains(
            r"\bTTF\b|\bTHE\b|\bPEG\b|\bNBP\b|\bZTP\b", regex=True, na=False,
        )
        section.loc[eugas_mask] = "EUGAS"
        jkm_mask = product_keys.str.contains(r"\bJKM\b", regex=True, na=False)
        section.loc[jkm_mask] = "JKM"
        section_order = ["USGAS", "Oil", "EUGAS", "JKM"]
    return section, section_order


def normalise_display_products(product_series, section_series):
    display_product = product_series.fillna("").astype(str).str.strip()
    display_product.loc[display_product.str.upper().eq("MED")] = "ATL"
    eugas_mask = section_series.eq("EUGAS")
    display_product.loc[eugas_mask] = (
        display_product.loc[eugas_mask]
        .str.extract(r"^([A-Za-z]+)", expand=False)
        .fillna(display_product.loc[eugas_mask])
        .str.upper()
    )
    return display_product


def tourmaline_contract_mask(rows):
    return clean_text_series(rows["MATCHED CONTRACT"]).str.contains(
        r"(?<![A-Z0-9])TOURMALINE(?![A-Z0-9])", regex=True,
    )


def tourmaline_aec_mask(rows):
    is_aec = clean_text_series(rows["PRODUCT"]).str.contains(
        r"(?<![A-Z0-9])AEC(?![A-Z0-9])", regex=True,
    )
    return tourmaline_contract_mask(rows) & is_aec


def tourmaline_physical_aeco_mask(rows):
    # MTM is the physical AECO marker for Tourmaline, not a global rule.
    # An explicit AEC product remains the basis even if D also says MTM.
    product = clean_text_series(rows["PRODUCT"])
    explicit_physical = (
        rows["TYPE"].eq("PHYSICAL")
        & product.isin({"AECO", "AECO PHYSICAL", "PHYSICAL AECO"})
    )
    return (
        tourmaline_contract_mask(rows) & (rows["IS MTM"] | explicit_physical)
        & rows["TYPE"].ne("CARGO") & ~tourmaline_aec_mask(rows)
    )


# ============================================================
# NUMBER FORMATTING AND EXPOSURE TABLE
# ============================================================


def format_number(value):
    if pd.isna(value) or abs(value) < 0.00001:
        return "-"
    if value < 0:
        return f"({abs(value):,.2f})"
    return f"{value:,.2f}"


def build_exposure_table(filtered_data, section_order, selected_year, selected_type):
    """Use IFRS years for allocation and actual exposure months for drill-down."""
    table_data = filtered_data.copy()
    if selected_year == "All Years":
        column_field = "IFRS YEAR"
        source_columns = sorted(table_data[column_field].unique().tolist())
        display_column_map = {year: str(year) for year in source_columns}
    else:
        table_data = table_data.loc[table_data["IFRS YEAR"].eq(int(selected_year))].copy()
        table_data["EXPOSURE MONTH"] = table_data["EXPOSURE DATE"].dt.to_period("M")
        column_field = "EXPOSURE MONTH"
        source_columns = sorted(table_data[column_field].unique().tolist())
        display_column_map = {month: month.strftime("%b-%y") for month in source_columns}

    detail = pd.pivot_table(
        table_data,
        index=["SECTION", "MATCHED CONTRACT", "DISPLAY PRODUCT"],
        columns=column_field,
        values="VOLUME_TBTU",
        aggfunc="sum",
        fill_value=0,
    )
    detail = detail.reindex(columns=source_columns, fill_value=0).reset_index()
    detail = detail.loc[detail["SECTION"].isin(section_order)]
    show_side_totals = selected_type in {"CARGO", "PHYSICAL"}
    output_rows = []
    subtotal_row_indexes = []

    for section_name in section_order:
        section_data = detail.loc[detail["SECTION"].eq(section_name)].copy()
        if section_data.empty:
            continue
        section_data = section_data.sort_values(by=["MATCHED CONTRACT", "DISPLAY PRODUCT"])
        for _, row in section_data.iterrows():
            contract = row["MATCHED CONTRACT"]
            output_row = {
                "Section": section_name,
                "Contract": contract,
                "Product": row["DISPLAY PRODUCT"],
            }
            for source_column in source_columns:
                output_row[display_column_map[source_column]] = row[source_column]
            if show_side_totals:
                output_row["Row Total"] = sum(row[column] for column in source_columns)
            output_rows.append(output_row)

        subtotal_row = {"Section": section_name, "Contract": f"{section_name} TOTAL", "Product": ""}
        for source_column in source_columns:
            subtotal_row[display_column_map[source_column]] = section_data[source_column].sum()
        if show_side_totals:
            subtotal_row["Row Total"] = section_data[source_columns].sum().sum()
        subtotal_row_indexes.append(len(output_rows))
        output_rows.append(subtotal_row)

    # Use detail only: summing the rendered rows would count subtotals twice.
    if selected_type == "CARGO" and not detail.empty:
        grand_total = {"Section": "", "Contract": "ALL LNG TOTAL", "Product": ""}
        for source_column in source_columns:
            grand_total[display_column_map[source_column]] = detail[source_column].sum()
        grand_total["Row Total"] = detail[source_columns].sum().sum()
        subtotal_row_indexes.append(len(output_rows))
        output_rows.append(grand_total)

    value_columns = [display_column_map[column] for column in source_columns]
    if show_side_totals:
        value_columns.append("Row Total")
    output = pd.DataFrame(output_rows, columns=["Section", "Contract", "Product"] + value_columns)
    return output, value_columns, subtotal_row_indexes


def build_tourmaline_aec_breakdown(filtered_rows, selected_year):
    """Keep the physical trade, booked basis and financial legs distinct."""
    basis_rows = filtered_rows.loc[tourmaline_aec_mask(filtered_rows)].copy()
    physical_rows = filtered_rows.loc[tourmaline_physical_aeco_mask(filtered_rows)].copy()
    if basis_rows.empty and physical_rows.empty:
        return pd.DataFrame()

    def aggregate(rows):
        periods = rows["IFRS YEAR"] if selected_year == "All Years" else rows["EXPOSURE DATE"].dt.to_period("M")
        return rows.groupby(periods)["VOLUME_TBTU"].sum()

    basis = aggregate(basis_rows)
    physical = aggregate(physical_rows)
    breakdown = pd.DataFrame({
        "Exposure": ["AECO Physical (MTM)", "AEC basis (booked)", "AECO Financial (AEC leg)", "HH Financial (AEC leg)"],
    })
    for period in sorted(set(basis.index) | set(physical.index)):
        label = str(period) if selected_year == "All Years" else period.strftime("%b-%y")
        volume = basis.get(period, 0)
        breakdown[label] = [physical.get(period, 0), volume, volume, -volume]
    return breakdown


# ============================================================
# TABLE STYLING
# ============================================================


def style_table(numeric_df, display_df, subtotal_rows, value_columns):
    def apply_row_style(row):
        styles = []
        is_subtotal = row.name in subtotal_rows
        for column in display_df.columns:
            cell_style = "text-align: center; vertical-align: middle;"
            is_negative = (
                column in value_columns
                and pd.notna(numeric_df.loc[row.name, column])
                and numeric_df.loc[row.name, column] < 0
            )
            if is_subtotal:
                cell_style += (
                    "background-color: #245848; font-weight: bold; "
                    "border-top: 2px solid #6e9978; border-bottom: 1px solid #6e9978; "
                )
                cell_style += "color: #ff4b4b;" if is_negative else "color: white;"
            elif is_negative:
                cell_style += "color: #dc2626; font-weight: 600;"
            styles.append(cell_style)
        return styles

    return display_df.style.apply(apply_row_style, axis=1).set_table_styles([
        {"selector": "thead th", "props": [
            ("background-color", "#173d37"), ("color", "#ffffff"),
            ("font-weight", "700"), ("text-align", "center"),
            ("vertical-align", "middle"), ("border-bottom", "2px solid #6e9978"),
            ("padding", "10px"),
        ]},
        {"selector": "tbody td", "props": [
            ("text-align", "center"), ("vertical-align", "middle"), ("padding", "8px"),
        ]},
        {"selector": "th.row_heading", "props": [("display", "none")]},
        {"selector": "th.blank", "props": [("display", "none")]},
    ])


# ============================================================
# LOAD AND VALIDATE WORKBOOK
# ============================================================

file_bytes = uploaded_file.getvalue()
try:
    with st.spinner("Loading workbook..."):
        trades, cargo_refs = read_workbook(file_bytes)
except Exception as error:
    st.error(f"Failed to read DB: {error}")
    st.stop()

missing_columns = [column for column in REQUIRED_COLUMNS if column not in trades.columns]
if missing_columns:
    st.error(f"Missing TRADESNEW columns: {missing_columns}")
    st.stop()

reference_dictionary = build_reference_mapping(cargo_refs)
if not reference_dictionary:
    st.error("No references could be read from the 'All cargo refs' worksheet.")
    st.stop()

with st.spinner("Cleaning data and matching references..."):
    data = prepare_data(trades, reference_dictionary)

data = data.loc[data["IFRS YEAR"].ge(MIN_IFRS_YEAR)].copy()


# ============================================================
# MAIN CONTROLS
# ============================================================

control1, control2 = st.columns([1.2, 1])
with control1:
    selected_type = st.radio(
        "Exposure Type", options=list(EXPOSURE_LABELS),
        format_func=EXPOSURE_LABELS.__getitem__, horizontal=True,
    )
selected_type_label = EXPOSURE_LABELS[selected_type]
available_years = sorted(data["IFRS YEAR"].unique().tolist())

with control2:
    selected_year = st.selectbox(
        "IFRS Year View", options=["All Years"] + available_years,
        help="The drill-down shows actual exposure months, including adjacent calendar years.",
    )
    include_regas = st.toggle(
        "Include regas (Dunkerque, Mukran, Hanseatic)", value=False, key="include_regas",
    )
    include_prospective = st.toggle(
        "Include prospective", value=False, key="include_prospective",
        help="Include rows marked Prospective in TRADESNEW column O.",
    )

search = st.text_input("Search contract, reference or product", placeholder="Enter search text")


# ============================================================
# YEAR MISMATCH CHECK
# ============================================================

mismatch_mask = data["YEAR MISMATCH"]
if not include_prospective:
    mismatch_mask = mismatch_mask & ~data["IS PROSPECTIVE"]
year_mismatches = data.loc[mismatch_mask].copy()
if not year_mismatches.empty:
    st.warning(
        f"{len(year_mismatches):,} exposure rows across "
        f"{year_mismatches['CARGO#/TRADEID'].nunique():,} unique references have an "
        "EXPOSURE DATE year that differs from IFRS YEAR. The exposure remains allocated "
        "to its IFRS YEAR, while the drill-down shows the actual exposure month and year."
    )
    with st.expander("View exposure year mismatches"):
        mismatch_display = year_mismatches[YEAR_MISMATCH_COLUMNS].sort_values(
            by=["IFRS YEAR", "EXPOSURE DATE", "CARGO#/TRADEID"]
        )
        st.dataframe(display_exposure_types(mismatch_display), use_container_width=True, hide_index=True)


# ============================================================
# FILTER BY TYPE, IFRS YEAR, PROSPECTIVE AND REGAS
# ============================================================

# Route the physical AECO trade to Index without changing the source TYPE.
view_type = data["TYPE"].mask(tourmaline_physical_aeco_mask(data), "PHYSICAL")
filtered_before_contracts = data.loc[view_type.eq(selected_type)].copy()
if selected_year != "All Years":
    filtered_before_contracts = filtered_before_contracts.loc[
        filtered_before_contracts["IFRS YEAR"].eq(int(selected_year))
    ].copy()
if not include_prospective:
    filtered_before_contracts = filtered_before_contracts.loc[
        ~filtered_before_contracts["IS PROSPECTIVE"]
    ].copy()

regas_lookup = {
    clean_text(alias): terminal
    for terminal, aliases in REGAS_CONTRACTS.items()
    for alias in aliases
}
contract_for_regas = filtered_before_contracts["MATCHED CONTRACT"].fillna(
    filtered_before_contracts["TRADESNEW CONTRACT"]
)
regas_terminal = clean_text_series(contract_for_regas).map(regas_lookup)
is_regas = regas_terminal.notna()
if is_regas.any():
    summary = ", ".join(f"{terminal}: {regas_terminal.eq(terminal).sum():,}" for terminal in REGAS_CONTRACTS)
    status = "available for selection" if include_regas else "excluded"
    st.caption(f"Regas rows {status} in this type/year: {summary}")
else:
    st.caption("No regas contracts recognised in this type/year.")
if not include_regas:
    filtered_before_contracts = filtered_before_contracts.loc[~is_regas].copy()


# ============================================================
# CLASSIFY AND NORMALISE PRODUCTS
# ============================================================

filtered_before_contracts["SECTION"], section_order = classify_products(
    filtered_before_contracts["PRODUCT"], selected_type,
)
filtered_before_contracts["DISPLAY PRODUCT"] = normalise_display_products(
    filtered_before_contracts["PRODUCT"], filtered_before_contracts["SECTION"],
)

if selected_type == "CARGO":
    dnk_mask = filtered_before_contracts["IS DNK INDEX"]
    filtered_before_contracts.loc[dnk_mask, "SECTION"] = "NWE"
    filtered_before_contracts.loc[dnk_mask, "DISPLAY PRODUCT"] = "DNK"
else:
    aeco_physical_mask = tourmaline_physical_aeco_mask(filtered_before_contracts)
    filtered_before_contracts.loc[aeco_physical_mask, "SECTION"] = "USGAS"
    filtered_before_contracts.loc[aeco_physical_mask, "DISPLAY PRODUCT"] = "AECO Physical"


# ============================================================
# CONTRACT OPTIONS AND SESSION STATE
# ============================================================

available_contracts = sorted(filtered_before_contracts["MATCHED CONTRACT"].dropna().unique().tolist())
contract_context = (selected_type, selected_year, uploaded_file.name, sha256(file_bytes).hexdigest())

if st.session_state.get("last_contract_context") != contract_context:
    contract_selection = available_contracts.copy()
    st.session_state["last_contract_context"] = contract_context
    st.session_state.pop("product_selection", None)
    st.session_state.pop("last_product_context", None)
else:
    previous_options = set(st.session_state.get("previous_contract_options", []))
    previous_selection = set(st.session_state.get("saved_contract_selection", []))
    contract_selection = [
        contract for contract in available_contracts
        if contract in previous_selection or contract not in previous_options
    ]

st.session_state["previous_contract_options"] = available_contracts.copy()
st.session_state["saved_contract_selection"] = contract_selection.copy()

if not available_contracts:
    st.warning(f"No contracts could be matched for this {selected_type_label} selection.")
    unmatched_selection = filtered_before_contracts.loc[filtered_before_contracts["MATCHED CONTRACT"].isna()]
    if not unmatched_selection.empty:
        with st.expander("View unmatched references"):
            st.dataframe(
                display_exposure_types(unmatched_selection[UNMATCHED_COLUMNS]),
                use_container_width=True, hide_index=True,
            )
    st.stop()


def save_contract_selection():
    st.session_state["saved_contract_selection"] = list(st.session_state["contract_selection"])


st.subheader("Contract Selection")
contract_button1, contract_button2, _ = st.columns([1, 1, 4])
with contract_button1:
    if st.button("Select all contracts", use_container_width=True):
        st.session_state["saved_contract_selection"] = available_contracts.copy()
        st.rerun()
with contract_button2:
    if st.button("Clear all contracts", use_container_width=True):
        st.session_state["saved_contract_selection"] = []
        st.rerun()

st.session_state["contract_selection"] = contract_selection
selected_contracts = st.multiselect(
    "Contracts", options=available_contracts, key="contract_selection",
    placeholder="Select contracts to display",
    help="All contracts are selected by default. Remove a contract to exclude it.",
    on_change=save_contract_selection,
)
if not selected_contracts:
    st.warning("No contracts are selected. Select at least one contract.")
    st.stop()

filtered_after_contracts = filtered_before_contracts.loc[
    filtered_before_contracts["MATCHED CONTRACT"].isin(selected_contracts)
].copy()


# ============================================================
# PRODUCT OPTIONS AND SESSION STATE
# ============================================================

available_products = sorted(
    filtered_after_contracts["DISPLAY PRODUCT"].dropna().astype(str)
    .loc[lambda values: values.str.strip().ne("")].unique().tolist()
)
if not available_products:
    st.warning("No products were found for the selected contracts.")
    st.stop()

product_context = (contract_context, tuple(sorted(selected_contracts)))
if st.session_state.get("last_product_context") != product_context:
    st.session_state["product_selection"] = available_products.copy()
    st.session_state["last_product_context"] = product_context
else:
    previous_products = set(st.session_state.get("previous_product_options", []))
    selected_previous = set(st.session_state.get("product_selection", []))
    st.session_state["product_selection"] = [
        product for product in available_products
        if product in selected_previous or product not in previous_products
    ]
st.session_state["previous_product_options"] = available_products.copy()

st.subheader("Product Selection")
product_button1, product_button2, _ = st.columns([1, 1, 4])
with product_button1:
    if st.button("Select all products", use_container_width=True):
        st.session_state["product_selection"] = available_products.copy()
        st.rerun()
with product_button2:
    if st.button("Clear all products", use_container_width=True):
        st.session_state["product_selection"] = []
        st.rerun()

selected_products = st.multiselect(
    "Products", options=available_products, key="product_selection",
    placeholder="Select products to display",
    help="EUGAS products are consolidated to TTF, THE, PEG, NBP, or ZTP.",
)
if not selected_products:
    st.warning("No products are selected. Select at least one product.")
    st.stop()

filtered = filtered_after_contracts.loc[
    filtered_after_contracts["DISPLAY PRODUCT"].isin(selected_products)
].copy()


# ============================================================
# SEARCH FILTER AND DATA QUALITY
# ============================================================

if search:
    search_key = clean_text(search)
    contract_match = clean_text_series(filtered["MATCHED CONTRACT"]).str.contains(search_key, regex=False, na=False)
    reference_match = clean_text_series(filtered["CARGO#/TRADEID"]).str.contains(search_key, regex=False, na=False)
    product_match = clean_text_series(filtered["DISPLAY PRODUCT"]).str.contains(search_key, regex=False, na=False)
    filtered = filtered.loc[contract_match | reference_match | product_match].copy()

unmatched_data = filtered_before_contracts.loc[filtered_before_contracts["MATCHED CONTRACT"].isna()].copy()
unclassified_data = filtered_before_contracts.loc[
    filtered_before_contracts["MATCHED CONTRACT"].notna()
    & filtered_before_contracts["SECTION"].eq("Unclassified")
    & ~tourmaline_aec_mask(filtered_before_contracts)
].copy()

basis_mask = tourmaline_aec_mask(filtered)
matched = filtered.loc[
    ~basis_mask & filtered["MATCHED CONTRACT"].notna() & filtered["SECTION"].isin(section_order)
].copy()

# Put the implied legs in USGAS without adding the booked AEC basis again.
if basis_mask.any():
    basis_rows = filtered.loc[basis_mask].copy()
    aeco_leg = basis_rows.assign(SECTION="USGAS", **{"DISPLAY PRODUCT": "AECO Financial (AEC leg)"})
    hh_leg = basis_rows.assign(
        SECTION="USGAS",
        VOLUME_TBTU=-basis_rows["VOLUME_TBTU"],
        **{"DISPLAY PRODUCT": "HH Financial (AEC leg)"},
    )
    matched = pd.concat([matched, aeco_leg, hh_leg], ignore_index=True)
    if "USGAS" not in section_order:
        section_order = [*section_order, "USGAS"]

tourmaline_breakdown = build_tourmaline_aec_breakdown(filtered, selected_year)
if matched.empty and tourmaline_breakdown.empty:
    st.warning(f"No matched {selected_type_label} exposure records were found for the selected filters.")
    st.stop()


# ============================================================
# DISPLAY MAIN EXPOSURE
# ============================================================

if not matched.empty:
    exposure_table, value_columns, subtotal_rows = build_exposure_table(
        matched, section_order, selected_year, selected_type,
    )
    st.subheader(f"{selected_type_label} Exposure: {selected_year} (IFRS Year basis)")
    display_table = exposure_table.copy()
    for column in value_columns:
        display_table[column] = display_table[column].map(format_number)
    styled_table = style_table(exposure_table, display_table, subtotal_rows, value_columns)
    st.dataframe(styled_table, use_container_width=True, height=750, hide_index=True)
else:
    exposure_table = pd.DataFrame(columns=["Section", "Contract", "Product"])
    value_columns = []
    subtotal_rows = []
    st.info("No rows in the main exposure sections for these filters.")


# ============================================================
# DATA QUALITY WARNINGS
# ============================================================

if not unmatched_data.empty:
    unmatched_count = unmatched_data["CARGO#/TRADEID"].nunique()
    st.warning(f"{unmatched_count:,} references could not be matched to the 'All cargo refs' worksheet.")
    with st.expander("View unmatched references"):
        st.dataframe(display_exposure_types(unmatched_data[UNMATCHED_COLUMNS]), use_container_width=True, hide_index=True)

if not unclassified_data.empty:
    unclassified_count = unclassified_data["PRODUCT"].nunique()
    st.warning(f"{unclassified_count:,} products could not be assigned to a main section in the {selected_type_label} view.")
    with st.expander("View unclassified products"):
        st.dataframe(display_exposure_types(unclassified_data[UNCLASSIFIED_COLUMNS]), use_container_width=True, hide_index=True)


# ============================================================
# EXCEL DOWNLOAD
# ============================================================

output = BytesIO()
with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
    exposure_table.to_excel(writer, sheet_name="Exposure", index=False)
    workbook = writer.book
    worksheet = writer.sheets["Exposure"]

    header_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#173d37", "align": "center",
    })
    number_format = workbook.add_format({"num_format": '#,##0.00;[Red](#,##0.00)'})
    subtotal_text_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#245848",
    })
    subtotal_number_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#245848",
        "num_format": '#,##0.00;[Red](#,##0.00)',
    })

    for column_number, column_name in enumerate(exposure_table.columns):
        worksheet.write(0, column_number, column_name, header_format)
    worksheet.set_column(0, 0, 14)
    worksheet.set_column(1, 1, 30)
    worksheet.set_column(2, 2, 26)
    if value_columns:
        worksheet.set_column(3, 3 + len(value_columns) - 1, 15, number_format)

    for subtotal_index in subtotal_rows:
        excel_row = subtotal_index + 1
        for column_number in range(len(exposure_table.columns)):
            value = exposure_table.iloc[subtotal_index, column_number]
            if column_number < 3:
                worksheet.write(excel_row, column_number, value, subtotal_text_format)
            elif pd.isna(value):
                worksheet.write_blank(excel_row, column_number, None, subtotal_number_format)
            else:
                worksheet.write_number(excel_row, column_number, float(value), subtotal_number_format)
    worksheet.freeze_panes(1, 3)

    if not tourmaline_breakdown.empty:
        sheet_name = "Tourmaline AEC Legs"
        tourmaline_breakdown.to_excel(writer, sheet_name=sheet_name, index=False)
        leg_sheet = writer.sheets[sheet_name]
        for column_number, column_name in enumerate(tourmaline_breakdown.columns):
            leg_sheet.write(0, column_number, column_name, header_format)
        leg_sheet.set_column(0, 0, 28)
        leg_sheet.set_column(1, len(tourmaline_breakdown.columns) - 1, 13, number_format)
        leg_sheet.freeze_panes(1, 1)

    for diagnostic, columns, sheet_name in [
        (year_mismatches, YEAR_MISMATCH_COLUMNS, "Year Mismatches"),
        (unmatched_data, UNMATCHED_COLUMNS, "Unmatched References"),
        (unclassified_data, UNCLASSIFIED_COLUMNS, "Unclassified Products"),
    ]:
        if not diagnostic.empty:
            display_exposure_types(diagnostic[columns]).to_excel(writer, sheet_name=sheet_name, index=False)


download_year = "All_Years" if selected_year == "All Years" else str(selected_year)
st.download_button(
    label=f"Download {selected_type_label} Exposure Table",
    data=output.getvalue(),
    file_name=f"{selected_type_label}_Contract_Exposure_{download_year}_IFRS_Year.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
