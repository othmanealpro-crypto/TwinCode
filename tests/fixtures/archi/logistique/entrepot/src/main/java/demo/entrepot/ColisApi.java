package demo.entrepot;
import org.springframework.web.bind.annotation.*;
@RestController
@RequestMapping("/colis")
public class ColisApi {
    private final ColisRepository colis;
    ColisApi(ColisRepository colis) { this.colis = colis; }
    @GetMapping("/{id}") public Object un(@PathVariable Long id) { return colis.findById(id); }
}
