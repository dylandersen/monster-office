const models = new URL('./models/', import.meta.url);

export function loadModel(loader, id) {
  return loader.loadAsync(new URL(`${id}.glb`, models).href);
}
