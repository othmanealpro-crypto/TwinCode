import { supabase } from './supabase';
export const archiver = (id: number) => supabase.rpc('archiver_note', { nid: id });
export const rappeler = () => supabase.functions.invoke('rappel');
