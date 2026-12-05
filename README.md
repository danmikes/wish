# Wish-App
- Family wishes
- Flask, Python, Jinja, Bulma, SQLite

## Code
- [github](https://github.com/danmikes/wish)

## Install
- `fsync` (`uv sync`)

## Develop
- `frun` (`uv run flask run`)
- [view](http://localhost:5000)

## Database
- Create migration after changing model: `fdb migrate -m "message"`
- Apply locally: `fdb upgrade`
- Production migrates automatically on deploy

## Deploy
- `fpush` (`git push`)
- GitHub Actions calls `/update` on PythonAnywhere, which pulls, backs up database, migrates and reloads
- [health](https://dmikes.eu.pythonanywhere.com/health)
- [view](https://dmikes.eu.pythonanywhere.com)

## Manual deploy
Use this if `/update` fails. In PythonAnywhere Bash console:
- `bash ~/wish/script/deploy.sh`

## Admin
- [admin](https://dmikes.eu.pythonanywhere.com/admin)
- [user](https://dmikes.eu.pythonanywhere.com/admin/user)
- [wish](https://dmikes.eu.pythonanywhere.com/admin/wish)
