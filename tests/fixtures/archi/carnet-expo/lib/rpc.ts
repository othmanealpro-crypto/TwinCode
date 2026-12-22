import { supabase } from './supabase';
// Appelle une fonction Postgres par son nom ; exemple dans un commentaire : supabase.rpc('nom')
export async function appelerFonction(nom: string, params: object) {
  const reponse = await supabase.rpc(nom, params);
  return reponse.data;
}
