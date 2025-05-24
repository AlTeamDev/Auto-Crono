async def llenar_institucion(iframe_contenido, config):
    """Llena el formulario de institución del cliente"""
    # Acceder al iframe de la solapa
    iframe_solapa = iframe_contenido.frame_locator("#solapa_content")
    
    # NUEVA ESTRATEGIA: Usar evaluación de JavaScript para seleccionar la institución
    # (esto evita problemas con el componente select2 que no es visible directamente)
    await iframe_solapa.evaluate("""
    // Abrir el desplegable de select2
    document.querySelector('.select2-selection').click();
    
    // Esperar un momento para que aparezca el desplegable
    setTimeout(() => {
        // Buscar la opción deseada
        const opciones = document.querySelectorAll('.select2-results__option');
        for (let opcion of opciones) {
            if (opcion.textContent.includes('110 - CAJA DE AHORROS DE')) {
                opcion.click();
                break;
            }
        }
    }, 1000);
    """)
    
    # Esperar a que se procese la selección
    await iframe_solapa.page.wait_for_timeout(2000)
    
    # Llenar datos
    await iframe_solapa.get_by_label("Cargo").select_option(config['institucion']['cargo'])
    await iframe_solapa.get_by_label("Tipo Contrato").select_option(config['institucion']['tipo_contrato'])
    await iframe_solapa.get_by_label("Tipo de Pensión").select_option(config['institucion']['tipo_pension'])
    await iframe_solapa.get_by_label("Tipo de Remuneración").select_option(config['institucion']['tipo_remuneracion'])
    
    # Fecha de Contrato
    await iframe_solapa.get_by_role("textbox", name="Fecha Contrato").fill(config['institucion']['fecha_contrato'])
    
    # Marcar como Predeterminada si corresponde
    if config['institucion']['predeterminada']:
        await iframe_solapa.get_by_role("checkbox", name="Predeterminada").check()
    
    # Ingresar montos
    await iframe_solapa.get_by_role("textbox", name="Total Haberes", exact=True).fill(config['institucion']['total_haberes'])
    await iframe_solapa.get_by_role("textbox", name="Total Liquido", exact=True).fill(config['institucion']['total_liquido'])
    await iframe_solapa.get_by_role("textbox", name="Total Haberes Caja").fill(config['institucion']['total_haberes_caja'])
    await iframe_solapa.get_by_role("textbox", name="Total Liquido Caja").fill(config['institucion']['total_liquido_caja'])
    
    # Guardar cambios
    await iframe_solapa.get_by_text("Guardar").click()