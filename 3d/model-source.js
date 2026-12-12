const models = new URL('./models/', import.meta.url);
const version = new URL(import.meta.url).search;

export function modelURL(id) {
  return new URL(`${id}.glb${version}`, models).href;
}

export function loadModel(loader, id) {
  return loader.loadAsync(modelURL(id));
}
