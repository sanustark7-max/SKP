# STARK GLORY — Railway par host kaise karein

## Short answer

**Haan, host kar sakte ho — lekin "free" sirf shuru me hai.**
Railway ka tool `python main3.py --autoload` se headless worker ki tarah chalega:
phone band ho to bhi squad bots 24/7 chalte rahenge.

## Pehle ye samajh lo (important)

- **Panel (website) as-is nahi chalega.** `main3.py` me panel ka code hai, lekin use
  start karne wala code kahin call hi nahi hota, aur panel ke HTML pages
  (`dashboard.html` etc.) payload me hain hi nahi. Isliye Railway par **bots
  chalenge, panel nahi**. Panel chahiye to alag se patch + pages banana padenge —
  batao to bana dunga.
- **Wizard input maangta hai.** Bina `--autoload` ke tool terminal me option
  poochta hai (1/2/3, server, guild ID). Railway par koi keyboard nahi hota,
  to wo crash hoga. `railway.json` me start command pehle se
  `python main3.py --autoload` hai — ye `accounts.json` se accounts load karke
  seedha bots start kar deta hai. Ise mat badalna.
- **Accounts GitHub par jayenge.** `--autoload` ko `accounts.json` chahiye, isliye
  wo repo me commit hota hai. **Repo PRIVATE rakhna** — is file me real guest
  account ke UID/password hain. Public repo me mat daalna.

## Cost (Railway, Nov 2026 ke rates — badal sakte hain)

| Plan | Price | Kya milta hai |
|---|---|---|
| Trial (naya account) | $0, 30 din | One-time $5 credit, card nahi chahiye |
| Free (trial ke baad) | $0/month | Sirf $1/month credit, 1 vCPU, 0.5 GB RAM |
| Hobby | $5/month | $5 usage included |

24/7 chalne wala chhota service lagbhag **$6–7/month** khata hai
(0.5 GB RAM ~$5 + CPU ~$1–2). Matlab:
- **Trial ke $5 se ~2–3 hafte chalega.**
- **Free plan ka $1 credit ~4–5 din me khatam** — phir service ruk jayegi.
- Lamba chalana hai to **Hobby ($5/month)** lena padega. Railway me
  Settings → Usage Limits me limit set kar dena taaki bill zyada na bane.

## Steps

1. **GitHub par PRIVATE repo banao.**
2. **Is `payload` folder ki saari files repo ke root me push karo**
   (`main3.py`, `main.py`, `requirements.txt`, `railway.json`, `.gitignore`,
   `accounts.json`, baaki `.py` files). `token_cache.json` push mat karo.
3. **railway.app par GitHub se sign up karo** (Trial — card nahi chahiye).
4. **New Project → Deploy from GitHub repo** → apna repo select karo.
5. Deploy hote hi **Logs** kholo — `Loaded bot UID: ...` dikhna chahiye.
   Iska matlab bots chal rahe hain.
6. **Rukna ho to:** Railway dashboard me service ko Pause/Remove kar do.
   Dobara chalana ho to Redeploy.

## Kya-kya dhyaan rakhna

- **Restart par accounts safe hain**, kyunki `accounts.json` repo me hai —
  har deploy par wapas aa jata hai. `token_cache.json` dobara ban jata hai
  (login par), `glory.json` ka counter reset ho sakta hai (asli glory
  Garena ke server par hoti hai, file me nahi).
- **Volume ki zaroorat nahi** is setup me.
- **Garena datacenter IP dekh sakta hai.** Railway ke server ka IP phone
  wala nahi hota — kabhi-kabhi aise IPs flag hote hain. Agar bots login
  fail karein to ye ek possible wajah hai.
- **Panel kabhi patch karna ho** (public link se dashboard kholna), to pehle
  `ADMIN_PASSWORD` badalna — abhi wo `STARK` hai aur public URL par koi bhi
  login try kar sakta hai.
