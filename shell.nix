{ pkgs ? import <nixpkgs> {} }:
  pkgs.mkShell {
	nativeBuildInputs = with pkgs.buildPackages; [
		# Dependencies
		python312
		python312Packages.pygobject3
		gtk3
		webkitgtk_4_1

		# GNOME I/O TLS backend dependency
		glib-networking

		# GStreamer core and plugins
		gst_all_1.gstreamer
		gst_all_1.gst-plugins-base	# appsink
		gst_all_1.gst-plugins-good	# autoaudiosink
		gst_all_1.gst-plugins-bad

		# Finding dependencies
		pkg-config
	];

	GIO_MODULE_DIR = "${pkgs.glib-networking}/lib/gio/modules";

  	GST_PLUGIN_SYSTEM_PATH_1_0 = pkgs.lib.makeSearchPath "lib/gstreamer-1.0" [
		pkgs.gst_all_1.gst-plugins-base
		pkgs.gst_all_1.gst-plugins-good
		pkgs.gst_all_1.gst-plugins-bad
	];
}