def test_main_module_imports():
    import main

    assert callable(main.run_browser)
