.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara212 demo

grafico:
	./bin/ara212 grafico assets/grafico.svg

serve:
	./bin/ara212 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara212 grafico /tmp/grafico-212.svg
	diff assets/grafico.svg /tmp/grafico-212.svg
	./bin/ara212 demo > /dev/null
	./bin/ara212 analisar exemplo/comunidade.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
