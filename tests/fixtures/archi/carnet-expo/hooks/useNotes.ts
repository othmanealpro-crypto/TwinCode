import { supabase } from '../lib/supabase';
export function useNotes() {
  const lire = () => supabase.from('notes').select('*').order('id');
  const ajouter = (texte: string) => supabase.from('notes').insert({ texte });
  return { lire, ajouter };
}
