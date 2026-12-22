import { supabase } from '../lib/supabase';
export default function Reglages() { supabase.from('carnets').update({ titre: 'a' }).eq('id', 1); return (<></>); }
