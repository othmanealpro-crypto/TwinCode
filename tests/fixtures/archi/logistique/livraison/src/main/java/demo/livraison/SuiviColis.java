package demo.livraison;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;
@FeignClient(name = "entrepot")
public interface SuiviColis {
    @GetMapping("/colis/{id}") Object lire(@PathVariable Long id);
}
